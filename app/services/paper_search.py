"""
论文检索服务：四级级联检索（Semantic Scholar → arXiv → PubMed → Scopus）。
"""

from __future__ import annotations

import hashlib
import time

import httpx

# Semantic Scholar API base
S2_API = "https://api.semanticscholar.org/graph/v1"
ARXIV_API = "https://export.arxiv.org/api"
PUBMED_API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


class PaperSearchError(Exception):
    pass


class PaperSearcher:
    """四级级联文献检索器。"""

    def __init__(self, timeout: float = 10.0):
        self.client = httpx.AsyncClient(timeout=timeout)

    async def search(self, query: str, limit: int = 10) -> list[dict]:
        """
        级联检索：
        1. Semantic Scholar（主）
        2. arXiv（补充 preprint）
        3. PubMed（生物医学方向补充）
        4. 向量检索兜底（TODO）
        """
        papers: list[dict] = []
        seen_ids: set[str] = set()

        # Level 1: Semantic Scholar
        try:
            s2_papers = await self._search_semantic_scholar(query, limit)
            for p in s2_papers:
                pid = p.get("paperId", "")
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    papers.append(p)
        except Exception:
            pass  # 降级到下一级

        # Level 2: arXiv (补充最新 preprint)
        try:
            arxiv_papers = await self._search_arxiv(query, limit)
            for p in arxiv_papers:
                aid = p.get("arxiv_id", "")
                if aid and aid not in seen_ids:
                    seen_ids.add(aid)
                    papers.append(p)
        except Exception:
            pass

        # Level 3: PubMed
        try:
            pubmed_papers = await self._search_pubmed(query, limit)
            for p in pubmed_papers:
                pid = p.get("pmid", "")
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    papers.append(p)
        except Exception:
            pass

        # 按相关度排序（Semantic Scholar 的结果优先）
        return self._rank_papers(papers, query)[:limit]

    async def _search_semantic_scholar(self, query: str, limit: int) -> list[dict]:
        """Semantic Scholar 语义搜索。"""
        resp = await self.client.get(
            f"{S2_API}/paper/search",
            params={
                "query": query,
                "limit": min(limit, 20),
                "fields": "title,authors,year,abstract,citationCount,externalIds,publicationVenue",
            },
        )
        resp.raise_for_status()
        data = resp.json()
        return [
            {
                "source": "semantic_scholar",
                "paper_id": p.get("paperId"),
                "title": p.get("title", ""),
                "authors": [a.get("name") for a in p.get("authors", [])],
                "year": p.get("year"),
                "abstract": p.get("abstract", ""),
                "citation_count": p.get("citationCount", 0),
                "doi": (p.get("externalIds") or {}).get("DOI"),
                "arxiv_id": (p.get("externalIds") or {}).get("ArXiv"),
                "venue": (p.get("publicationVenue") or {}).get("name") if p.get("publicationVenue") else None,
            }
            for p in data.get("data", [])
        ]

    async def _search_arxiv(self, query: str, limit: int) -> list[dict]:
        """arXiv API 搜索。"""
        resp = await self.client.get(
            f"{ARXIV_API}/query",
            params={
                "search_query": f"all:{query}",
                "start": 0,
                "max_results": limit,
                "sortBy": "relevance",
            },
        )
        resp.raise_for_status()
        # 简单 XML 解析（避免引入依赖）
        import xml.etree.ElementTree as ET

        root = ET.fromstring(resp.text)
        ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
        papers = []
        for entry in root.findall("atom:entry", ns):
            arxiv_id = entry.find("atom:id", ns).text.split("/abs/")[-1] if entry.find("atom:id", ns) is not None else ""
            papers.append({
                "source": "arxiv",
                "paper_id": arxiv_id,
                "arxiv_id": arxiv_id,
                "title": entry.find("atom:title", ns).text.strip() if entry.find("atom:title", ns) is not None else "",
                "authors": [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)],
                "year": int(entry.find("atom:published", ns).text[:4]) if entry.find("atom:published", ns) is not None else None,
                "abstract": entry.find("atom:summary", ns).text.strip() if entry.find("atom:summary", ns) is not None else "",
                "citation_count": 0,
                "doi": None,
            })
        return papers

    async def _search_pubmed(self, query: str, limit: int) -> list[dict]:
        """PubMed Entrez API 搜索。仅当没有其他结果时补充。"""
        # ESearch → 获取 PMID 列表
        search_resp = await self.client.get(
            f"{PUBMED_API}/esearch.fcgi",
            params={
                "db": "pubmed",
                "term": query,
                "retmax": limit,
                "retmode": "json",
                "sort": "relevance",
            },
        )
        search_resp.raise_for_status()
        pmids = search_resp.json().get("esearchresult", {}).get("idlist", [])
        if not pmids:
            return []

        # EFetch → 获取摘要
        fetch_resp = await self.client.get(
            f"{PUBMED_API}/efetch.fcgi",
            params={
                "db": "pubmed",
                "id": ",".join(pmids),
                "retmode": "xml",
                "rettype": "abstract",
            },
        )
        fetch_resp.raise_for_status()

        import xml.etree.ElementTree as ET

        root = ET.fromstring(fetch_resp.text)
        papers = []
        for article in root.findall(".//PubmedArticle"):
            pmid = article.findtext(".//PMID", "")
            title = article.findtext(".//ArticleTitle", "")
            abstract = article.findtext(".//Abstract/AbstractText", "")
            year_text = article.findtext(".//PubDate/Year", "")
            papers.append({
                "source": "pubmed",
                "paper_id": f"pmid:{pmid}",
                "pmid": pmid,
                "title": title,
                "authors": [],
                "year": int(year_text) if year_text else None,
                "abstract": abstract,
                "citation_count": 0,
                "doi": None,
                "arxiv_id": None,
            })
        return papers

    @staticmethod
    def _rank_papers(papers: list[dict], _query: str) -> list[dict]:
        """按 引用数(30%) + 时效性(30%) + 来源质量(40%) 排序。"""
        current_year = time.localtime().tm_year

        def score(p: dict) -> float:
            citation_score = min(p.get("citation_count", 0) / 1000, 1.0) * 0.3
            year = p.get("year") or current_year
            recency = max(0, 1 - (current_year - year) / 10) * 0.3
            source_score = {"semantic_scholar": 0.4, "arxiv": 0.3, "pubmed": 0.25}.get(p.get("source", ""), 0.1)
            return citation_score + recency + source_score

        return sorted(papers, key=score, reverse=True)

    async def close(self):
        await self.client.aclose()
