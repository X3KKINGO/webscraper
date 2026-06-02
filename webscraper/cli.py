import argparse
import sys
import json
from .scraper import WebScraper

def main():
    parser = argparse.ArgumentParser(
        description="WebScraper CLI - Deep URL Discovery & Multi-Threading",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument("urls", nargs="+", help="Një ose më shumë URL-e")
    parser.add_argument("-t", "--type", 
                       choices=["text", "links", "urls", "images", "title", "all"], 
                       default="text", 
                       help="Lloji i të dhënave (urls = deep finder)")
    parser.add_argument("-o", "--output", help="Skedar output (JSON ose TXT)")
    parser.add_argument("-d", "--delay", type=float, default=0.5, help="Delay midis kërkesave")
    parser.add_argument("-w", "--workers", type=int, default=10, help="Numri i threads")
    parser.add_argument("--deep", action="store_true", help="Aktivizon Deep URL Discovery")
    parser.add_argument("--pretty", action="store_true", help="JSON i formatuar bukur")

    args = parser.parse_args()

    scraper = WebScraper(max_workers=args.workers)
    scraper.delay = args.delay

    print(f"🚀 Po skrapon {len(args.urls)} URL-e me {args.workers} threads...")

    if len(args.urls) == 1:
        if args.type == "urls":
            result = scraper.extract_all_urls(args.urls[0], deep=args.deep)
        elif args.type == "all":
            result = scraper._scrape_all(args.urls[0])
        else:
            result = getattr(scraper, f"extract_{args.type}")(args.urls[0])
    else:
        result = scraper.scrape_multiple(args.urls, args.type, deep=args.deep)

    # Output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            if args.output.endswith('.json') or isinstance(result, (dict, list)):
                json.dump(result, f, ensure_ascii=False, indent=4 if args.pretty else None)
            else:
                f.write(str(result))
        print(f"✅ U ruajt në: {args.output}")
    else:
        if isinstance(result, (dict, list)):
            print(json.dumps(result, ensure_ascii=False, indent=2 if args.pretty else None))
        else:
            print(result)

if __name__ == "__main__":
    main()