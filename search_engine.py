"""
Multi-source search engine — clean, no technical labels exposed to UI
"""
import os
import requests

NEWSAPI_KEY   = os.getenv("NEWSAPI_KEY", "")
MARKETAUX_KEY = os.getenv("MARKETAUX_KEY", "")
HEADERS       = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def search_web(query: str, max_results: int = 6) -> list[dict]:
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            return [
                {"title": r.get("title",""), "url": r.get("href","#"),
                 "snippet": r.get("body",""), "source": r.get("source","Web")}
                for r in ddgs.text(query, max_results=max_results)
            ]
    except Exception as e:
        print(f"[web] {e}")
        return []


def search_images(query: str, max_results: int = 9) -> list[str]:
    """Returns list of image URLs via DuckDuckGo image search."""
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
        urls = []
        with DDGS() as ddgs:
            for r in ddgs.images(query, max_results=max_results):
                img = r.get("image") or r.get("thumbnail")
                if img and img.startswith("http"):
                    urls.append(img)
        return urls[:max_results]
    except Exception as e:
        print(f"[images] {e}")
        return []


def search_wikipedia(query: str) -> dict | None:
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + \
              requests.utils.quote(query.replace(" ", "_"))
        r = requests.get(url, timeout=8, headers=HEADERS)
        if r.status_code == 200:
            d = r.json()
            if d.get("extract") and d.get("type") != "disambiguation":
                return {
                    "title":   d.get("title",""),
                    "url":     d.get("content_urls",{}).get("desktop",{}).get("page","#"),
                    "snippet": d.get("extract","")[:800],
                    "thumb":   d.get("thumbnail",{}).get("source",""),
                }
    except Exception as e:
        print(f"[wiki-direct] {e}")
    try:
        r = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action":"query","list":"search","srsearch":query,
                    "format":"json","srlimit":1},
            timeout=8, headers=HEADERS,
        )
        hits = r.json().get("query",{}).get("search",[])
        if hits:
            title = hits[0]["title"]
            r2 = requests.get(
                "https://en.wikipedia.org/api/rest_v1/page/summary/" +
                requests.utils.quote(title.replace(" ","_")),
                timeout=8, headers=HEADERS,
            )
            if r2.status_code == 200:
                d2 = r2.json()
                return {
                    "title":   d2.get("title", title),
                    "url":     d2.get("content_urls",{}).get("desktop",{}).get("page","#"),
                    "snippet": d2.get("extract", hits[0].get("snippet",""))[:800],
                    "thumb":   d2.get("thumbnail",{}).get("source",""),
                }
    except Exception as e:
        print(f"[wiki-search] {e}")
    return None


def search_news(query: str, max_results: int = 6) -> list[dict]:
    if not NEWSAPI_KEY:
        return []
    try:
        r = requests.get(
            "https://newsapi.org/v2/everything",
            params={"q":query,"pageSize":max_results,"sortBy":"publishedAt",
                    "language":"en","apiKey":NEWSAPI_KEY},
            timeout=10,
        )
        return [
            {"title":    a.get("title",""),
             "url":      a.get("url","#"),
             "snippet":  (a.get("description") or a.get("content") or "")[:300],
             "source":   a.get("source",{}).get("name",""),
             "published":(a.get("publishedAt") or "")[:10],
             "image":    a.get("urlToImage",""),
            }
            for a in r.json().get("articles",[])
            if a.get("title") and "[Removed]" not in a.get("title","")
        ]
    except Exception as e:
        print(f"[news] {e}")
        return []


def search_marketaux(query: str, max_results: int = 5) -> list[dict]:
    if not MARKETAUX_KEY:
        return []
    try:
        r = requests.get(
            "https://api.marketaux.com/v1/news/all",
            params={"search":query,"language":"en","limit":max_results,
                    "api_token":MARKETAUX_KEY},
            timeout=10,
        )
        return [
            {"title":           i.get("title",""),
             "url":             i.get("url","#"),
             "snippet":         (i.get("description") or i.get("snippet") or "")[:300],
             "source":          i.get("source",""),
             "published":       (i.get("published_at") or "")[:10],
             "sentiment_score": ((i.get("entities") or [{}])[0].get("sentiment_score")),
            }
            for i in r.json().get("data",[]) if i.get("title")
        ]
    except Exception as e:
        print(f"[marketaux] {e}")
        return []


def search_youtube(query: str, max_results: int = 6) -> list[dict]:
    import urllib.parse, xml.etree.ElementTree as ET
    try:
        encoded = urllib.parse.quote(query)
        r = requests.get(
            f"https://www.youtube.com/feeds/videos.xml?search_query={encoded}",
            timeout=12, headers=HEADERS,
        )
        if r.status_code != 200:
            raise Exception(f"HTTP {r.status_code}")
        root = ET.fromstring(r.content)
        ns   = {"atom":"http://www.w3.org/2005/Atom",
                "yt":  "http://www.youtube.com/xml/schemas/2015"}
        videos = []
        for entry in root.findall("atom:entry", ns)[:max_results]:
            title   = entry.findtext("atom:title",  default="", namespaces=ns)
            link_el = entry.find("atom:link", ns)
            link    = link_el.get("href","#") if link_el is not None else "#"
            vid     = entry.findtext("yt:videoId",  default="", namespaces=ns)
            author  = entry.findtext("atom:author/atom:name", default="", namespaces=ns)
            if title and vid:
                videos.append({"title":title,"url":link,"video_id":vid,
                               "thumbnail":f"https://img.youtube.com/vi/{vid}/mqdefault.jpg",
                               "author":author})
        return videos
    except Exception as e:
        print(f"[youtube-rss] {e}")
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            return [{"title":r.get("title",""),"url":r.get("content","#"),
                     "video_id":"","thumbnail":r.get("images",{}).get("medium",""),
                     "author":r.get("publisher","")}
                    for r in ddgs.videos(query, max_results=max_results)]
    except Exception as e:
        print(f"[youtube-ddg] {e}")
    return []


def get_crypto_price(query: str) -> dict | None:
    coin_map = {"bitcoin":"bitcoin","btc":"bitcoin","ethereum":"ethereum",
                "eth":"ethereum","solana":"solana","sol":"solana",
                "dogecoin":"dogecoin","doge":"dogecoin","xrp":"ripple",
                "ripple":"ripple","bnb":"binancecoin","cardano":"cardano"}
    coin_id = coin_map.get(query.lower().strip())
    if not coin_id:
        return None
    try:
        r = requests.get(
            f"https://api.coingecko.com/api/v3/coins/{coin_id}",
            params={"localization":"false","sparkline":"false"},
            timeout=8, headers=HEADERS,
        )
        d  = r.json()
        md = d.get("market_data",{})
        return {"name":d.get("name",""),"symbol":d.get("symbol","").upper(),
                "price_usd":md.get("current_price",{}).get("usd",0),
                "change_24h":md.get("price_change_percentage_24h",0),
                "market_cap":md.get("market_cap",{}).get("usd",0)}
    except Exception as e:
        print(f"[crypto] {e}")
        return None


def get_country_info(query: str) -> dict | None:
    try:
        r = requests.get(
            f"https://restcountries.com/v3.1/name/{requests.utils.quote(query)}",
            timeout=8, headers=HEADERS,
        )
        if r.status_code == 200:
            c = r.json()[0]
            return {"name":c.get("name",{}).get("common",""),
                    "capital":(c.get("capital") or [""])[0],
                    "region":c.get("region",""),
                    "population":c.get("population",0),
                    "flag":c.get("flags",{}).get("png","")}
    except Exception as e:
        print(f"[countries] {e}")
    return None


def search_books(query: str) -> list[dict]:
    try:
        r = requests.get(
            "https://openlibrary.org/search.json",
            params={"q":query,"limit":3,"fields":"title,author_name,first_publish_year,key"},
            timeout=8, headers=HEADERS,
        )
        return [{"title":d.get("title",""),
                 "author":", ".join(d.get("author_name",[])[:2]),
                 "year":d.get("first_publish_year",""),
                 "url":"https://openlibrary.org"+d.get("key","")}
                for d in r.json().get("docs",[])[:3]]
    except Exception as e:
        print(f"[books] {e}")
        return []


def get_youtube_transcript(video_id: str) -> str:
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        t = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([x["text"] for x in t])[:3000]
    except Exception as e:
        print(f"[transcript] {e}")
        return ""


def multi_search(query: str) -> dict:
    from concurrent.futures import ThreadPoolExecutor, as_completed
    results = {"web":[],"news":[],"wikipedia":None,"youtube":[],"market":[],
               "books":[],"crypto":None,"country":None,"images":[],"query":query}
    with ThreadPoolExecutor(max_workers=9) as ex:
        futures = {
            ex.submit(search_web,       query, 6): "web",
            ex.submit(search_news,      query, 6): "news",
            ex.submit(search_wikipedia, query):    "wikipedia",
            ex.submit(search_youtube,   query, 6): "youtube",
            ex.submit(search_marketaux, query, 5): "market",
            ex.submit(search_books,     query):    "books",
            ex.submit(get_crypto_price, query):    "crypto",
            ex.submit(get_country_info, query):    "country",
            ex.submit(search_images,    query, 9): "images",
        }
        for future in as_completed(futures):
            key = futures[future]
            try:
                results[key] = future.result()
            except Exception as e:
                print(f"[{key}] {e}")
    return results