
# Huawei Image Downloader V3 (Network Listener Prototype)
import os
import requests
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

HEADERS={"User-Agent":"Mozilla/5.0"}

IMAGE_EXT=(".jpg",".jpeg",".png",".webp",".avif")

def load_products():
    items=[]
    with open("products.txt","r",encoding="utf-8") as f:
        for line in f:
            if "|" not in line:
                continue
            n,u=line.strip().split("|",1)
            items.append((n.strip(),u.strip()))
    return items

def download(name,urls):
    out=os.path.join("images",name)
    os.makedirs(out,exist_ok=True)
    s=requests.Session()
    ok=0
    seen=set()
    for u in urls:
        if u in seen:
            continue
        seen.add(u)
        try:
            r=s.get(u,headers=HEADERS,timeout=20)
            if r.status_code!=200 or len(r.content)<5000:
                continue
            ext=".jpg"
            lu=u.lower()
            for e in IMAGE_EXT:
                if e in lu:
                    ext=e
                    break
            with open(os.path.join(out,f"image_{ok}{ext}"),"wb") as f:
                f.write(r.content)
            ok+=1
        except Exception:
            pass
    print(f"{name}: 下载 {ok} 张")

def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=False)
        for name,url in load_products():
            page=browser.new_page(viewport={"width":1600,"height":900})
            found=set()

            def on_response(resp):
                try:
                    ctype=(resp.headers.get("content-type") or "").lower()
                    if "image" in ctype:
                        found.add(resp.url)
                        return
                    lu=resp.url.lower()
                    if any(x in lu for x in IMAGE_EXT):
                        found.add(resp.url)
                except Exception:
                    pass

            page.on("response", on_response)

            print("="*60)
            print(name)
            page.goto(url,wait_until="domcontentloaded",timeout=90000)

            for _ in range(6):
                page.mouse.wheel(0,5000)
                page.wait_for_timeout(1000)

            page.wait_for_timeout(5000)

            print(f"Network 捕获 {len(found)} 张图片")
            download(name,sorted(found))
            page.close()
        browser.close()

if __name__=="__main__":
    main()
