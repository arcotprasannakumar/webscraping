# import json
# import re
# from urllib.parse import urljoin
# from playwright.sync_api import sync_playwright

# # =====================================
# # CATEGORY URLS
# # =====================================

# CATEGORY_URLS = [
#     "https://www.eleczo.com/low-voltage-switchgear/mccb-moulded-case-circuit-breaker.html"
# ]

# OUTPUT_FILE = "products.json"

# # =====================================
# # HELPERS
# # =====================================

# def clean_price(text):
#     if not text:
#         return ""

#     match = re.search(r"(\d+(?:,\d+)*(?:\.\d+)?)", text)

#     if match:
#         return match.group(1).replace(",", "")

#     return ""


# def unique_list(items):
#     return list(dict.fromkeys(items))


# # =====================================
# # SCRAPE PRODUCT PAGE
# # =====================================

# def scrape_product(page, url):

#     product = {
#         "category": "",
#         "subcategory": "",
#         "child_category": "",
#         "brand": "",
#         "product_name": "",
#         "sku": "",
#         "price": "",
#         "product_url": url,
#         "images": [],
#         "documents": [],
#         "specifications": {}
#     }

#     page.goto(url, timeout=60000)

#     # product name
#     try:
#         product["product_name"] = page.locator("h1").first.inner_text().strip()
#     except:
#         pass

#     # price
#     try:
#         price_text = page.locator("[class*='price']").first.inner_text()
#         product["price"] = clean_price(price_text)
#     except:
#         pass

#     # brand
#     try:
#         brand = page.locator("a[href*='brand']")
#         if brand.count() > 0:
#             product["brand"] = brand.first.inner_text().strip()
#     except:
#         pass

#     # breadcrumb categories
#     try:
#         crumbs = page.locator(".breadcrumbs a").all_inner_texts()

#         if len(crumbs) > 1:
#             product["category"] = crumbs[1]

#         if len(crumbs) > 2:
#             product["subcategory"] = crumbs[2]

#         if len(crumbs) > 3:
#             product["child_category"] = crumbs[3]

#     except:
#         pass

#     # images
#     try:
#         images = page.locator("img").all()

#         for img in images:
#             src = img.get_attribute("src")

#             if src and "product" in src.lower():
#                 product["images"].append(urljoin(url, src))

#         product["images"] = unique_list(product["images"])

#     except:
#         pass

#     # PDF documents
#     try:
#         pdfs = page.locator("a[href$='.pdf']").all()

#         for p in pdfs:
#             href = p.get_attribute("href")

#             if href:
#                 product["documents"].append(urljoin(url, href))

#         product["documents"] = unique_list(product["documents"])

#     except:
#         pass

#     # specifications
#     try:
#         rows = page.locator("table tr").all()

#         for r in rows:
#             cols = r.locator("td").all_inner_texts()

#             if len(cols) == 2:
#                 key = cols[0].strip()
#                 val = cols[1].strip()

#                 if key and val:
#                     product["specifications"][key] = val

#     except:
#         pass

#     return product


# # =====================================
# # MAIN SCRAPER
# # =====================================

# def scrape():

#     products = []

#     with sync_playwright() as p:

#         browser = p.chromium.launch(headless=True)
#         page = browser.new_page()

#         for category_url in CATEGORY_URLS:

#             print("\nOpening category:", category_url)

#             page.goto(category_url, timeout=60000)

#             links = page.locator("a[href*='.html']").all()

#             product_links = []

#             for link in links:

#                 href = link.get_attribute("href")

#                 if href and href.endswith(".html"):

#                     full_url = urljoin(category_url, href)

#                     if "privacy" in full_url.lower():
#                         continue

#                     product_links.append(full_url)

#             product_links = unique_list(product_links)

#             print("Products discovered:", len(product_links))

#             for url in product_links:

#                 try:

#                     print("Scraping:", url)

#                     product = scrape_product(page, url)

#                     if product["product_name"]:
#                         products.append(product)

#                 except Exception as e:

#                     print("Failed:", url)

#         browser.close()

#     with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
#         json.dump(products, f, indent=4)

#     print("\nSaved JSON file:", OUTPUT_FILE)
#     print("Total products:", len(products))


# # =====================================
# # RUN SCRIPT
# # =====================================

# if __name__ == "__main__":
#     scrape()

# import json
# import re
# import time
# from pathlib import Path
# from urllib.parse import urljoin, urlparse

# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# # =====================================
# # CONFIG
# # =====================================

# CATEGORY_URLS = [
#     "https://www.eleczo.com/wiring-devices/switch.html",
#     "https://www.eleczo.com/wiring-devices/bell-push-switches.html",
#     "https://www.eleczo.com/wiring-devices/gang-switches.html",
#     "https://www.eleczo.com/wiring-devices/socket.html",
#     "https://www.eleczo.com/wiring-devices/fan-regulators-dimmers.html",
#     "https://www.eleczo.com/wiring-devices/light-dimmers.html",
#     "https://www.eleczo.com/wiring-devices/cover-plates.html",
#     "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/concealed-box.html",
#     "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/surface-mounting-box.html",
#     "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/plexo-box.html",
#     "https://www.eleczo.com/wiring-devices/telephone-information-outlet.html",
#     "https://www.eleczo.com/wiring-devices/audio-video-sockets.html",
#     "https://www.eleczo.com/wiring-devices/foot-light.html",
#     "https://www.eleczo.com/wiring-devices/doorbells.html",
#     "https://www.eleczo.com/wiring-devices/spike-busters.html",
#     "https://www.eleczo.com/wiring-devices/tv-outlet.html",
#     "https://www.eleczo.com/wiring-devices/usb-outlet.html",
#     "https://www.eleczo.com/wiring-devices/blank-plates.html",
#     "https://www.eleczo.com/wiring-devices/hotel-hospitality.html",
#     "https://www.eleczo.com/wiring-devices/pop-up-box-and-accessories.html",
#     "https://www.eleczo.com/wiring-devices/motor-starter.html",
#     "https://www.eleczo.com/wiring-devices/modular-mcb.html",
#     "https://www.eleczo.com/wiring-devices/automation.html",
#     "https://www.eleczo.com/wiring-devices/plugs-and-connectors.html"
# ]

# OUTPUT_FILE = "products.json"
# FAILED_URLS_FILE = "failed_urls.json"

# HEADLESS = True
# PAGE_TIMEOUT = 60000
# WAIT_BETWEEN_REQUESTS = 0.8


# # =====================================
# # HELPERS
# # =====================================

# def clean_text(text: str) -> str:
#     if not text:
#         return ""
#     return re.sub(r"\s+", " ", text).strip()


# def clean_price(text: str) -> str:
#     if not text:
#         return ""
#     match = re.search(r"(\d+(?:,\d+)*(?:\.\d+)?)", text)
#     return match.group(1).replace(",", "") if match else ""


# def slugify(text: str) -> str:
#     text = clean_text(text).lower()
#     text = re.sub(r"[^a-z0-9]+", "-", text)
#     return text.strip("-")


# def normalize_url(url: str) -> str:
#     if not url:
#         return ""
#     parsed = urlparse(url)
#     parsed = parsed._replace(query="", fragment="")
#     return parsed.geturl().rstrip("/")


# def unique_list(items):
#     seen = set()
#     result = []
#     for item in items:
#         if item and item not in seen:
#             seen.add(item)
#             result.append(item)
#     return result


# def safe_get_text(locator, index=0):
#     try:
#         if locator.count() > index:
#             return clean_text(locator.nth(index).inner_text())
#     except Exception:
#         pass
#     return ""


# def safe_get_attr(locator, attr, index=0):
#     try:
#         if locator.count() > index:
#             return locator.nth(index).get_attribute(attr)
#     except Exception:
#         pass
#     return None


# def load_json_list(filepath: str):
#     path = Path(filepath)
#     if not path.exists():
#         return []
#     try:
#         with open(path, "r", encoding="utf-8") as f:
#             data = json.load(f)
#             return data if isinstance(data, list) else []
#     except Exception:
#         return []


# def save_json(filepath: str, data):
#     with open(filepath, "w", encoding="utf-8") as f:
#         json.dump(data, f, indent=2, ensure_ascii=False)


# def append_failed(failed_records, url: str, error: str):
#     failed_records.append({
#         "url": url,
#         "error": str(error)
#     })
#     save_json(FAILED_URLS_FILE, failed_records)


# # =====================================
# # URL / PAGE FILTERS
# # =====================================

# def is_blocked_url(url: str) -> bool:
#     lower = url.lower()
#     blocked_parts = [
#         "about-us",
#         "privacy",
#         "terms",
#         "contact",
#         "wishlist",
#         "checkout",
#         "cart",
#         "login",
#         "register",
#         "customer",
#         "account",
#         "returns",
#         "faq",
#         "blog",
#         "track-order",
#         "brand",
#         "all-categories",
#     ]
#     return any(part in lower for part in blocked_parts)


# def is_probable_product_page(page) -> bool:
#     """
#     Reject category/listing/navigation pages.
#     Accept only pages with enough product-detail signals.
#     """
#     try:
#         h1 = safe_get_text(page.locator("h1"))
#         if not h1:
#             return False

#         bad_titles = {
#             "About Us",
#             "All Categories",
#             "Shop by Brands",
#             "Brands",
#         }
#         if h1 in bad_titles:
#             return False

#         signals = 0

#         # Product title
#         if h1:
#             signals += 1

#         # Price
#         try:
#             if page.locator("[class*='price']").count() > 0:
#                 signals += 1
#         except Exception:
#             pass

#         # SKU
#         try:
#             if page.locator("[itemprop='sku']").count() > 0 or page.locator("text=SKU").count() > 0:
#                 signals += 1
#         except Exception:
#             pass

#         # Product media
#         try:
#             if page.locator("img[src*='catalog/product']").count() > 0:
#                 signals += 1
#         except Exception:
#             pass

#         # Specs/details section
#         try:
#             if page.locator("table").count() > 0 or page.locator("dt").count() > 0:
#                 signals += 1
#         except Exception:
#             pass

#         return signals >= 3
#     except Exception:
#         return False


# # =====================================
# # LISTING SCRAPING
# # =====================================

# def collect_product_links_from_current_page(page, base_url: str):
#     links = []

#     selectors = [
#         "a.product-item-link",
#         ".product-item a[href*='.html']",
#         ".products-grid a[href*='.html']",
#         ".product-items a[href*='.html']",
#         "ol.products li a[href*='.html']",
#     ]

#     for selector in selectors:
#         try:
#             loc = page.locator(selector)
#             count = loc.count()
#             for i in range(count):
#                 href = loc.nth(i).get_attribute("href")
#                 if not href:
#                     continue
#                 full_url = normalize_url(urljoin(base_url, href))
#                 if full_url and not is_blocked_url(full_url):
#                     links.append(full_url)
#         except Exception:
#             continue

#     return unique_list(links)


# def get_next_page_url(page, current_url: str):
#     next_selectors = [
#         "a.next",
#         ".pages-item-next a",
#         "a.action.next",
#         "link[rel='next']",
#     ]

#     for selector in next_selectors:
#         try:
#             loc = page.locator(selector)
#             if loc.count() > 0:
#                 href = loc.first.get_attribute("href")
#                 if href:
#                     return normalize_url(urljoin(current_url, href))
#         except Exception:
#             continue

#     return None


# def collect_all_product_links(page, category_url: str):
#     visited_listing_pages = set()
#     all_product_links = []

#     next_url = normalize_url(category_url)

#     while next_url and next_url not in visited_listing_pages:
#         visited_listing_pages.add(next_url)
#         print(f"\nOpening listing page: {next_url}")

#         try:
#             page.goto(next_url, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")
#             page.wait_for_timeout(2000)
#         except PlaywrightTimeoutError:
#             print(f"Timeout while opening listing page: {next_url}")
#             break
#         except Exception as e:
#             print(f"Failed listing page: {next_url} -> {e}")
#             break

#         current_links = collect_product_links_from_current_page(page, next_url)
#         print(f"Discovered product links on this page: {len(current_links)}")
#         all_product_links.extend(current_links)

#         new_next = get_next_page_url(page, next_url)
#         if not new_next or new_next in visited_listing_pages:
#             break

#         next_url = new_next
#         time.sleep(WAIT_BETWEEN_REQUESTS)

#     return unique_list(all_product_links)


# # =====================================
# # DETAIL EXTRACTION
# # =====================================

# def extract_breadcrumbs(page):
#     data = {
#         "category": "",
#         "subcategory": "",
#         "child_category": "",
#     }

#     try:
#         crumbs = page.locator(".breadcrumbs a, .breadcrumbs strong").all_inner_texts()
#         crumbs = [clean_text(c) for c in crumbs if clean_text(c)]

#         # Usually: Home > All Categories > Main > Sub > Product
#         if len(crumbs) > 1:
#             data["category"] = crumbs[1]
#         if len(crumbs) > 2:
#             data["subcategory"] = crumbs[2]
#         if len(crumbs) > 3:
#             data["child_category"] = crumbs[3]
#     except Exception:
#         pass

#     return data


# def extract_product_name(page) -> str:
#     return safe_get_text(page.locator("h1"))


# def extract_sku(page) -> str:
#     try:
#         sku = safe_get_text(page.locator("[itemprop='sku']"))
#         if sku:
#             return sku
#     except Exception:
#         pass

#     try:
#         texts = page.locator("text=SKU").all_inner_texts()
#         for text in texts:
#             cleaned = clean_text(text)
#             cleaned = cleaned.replace("SKU", "").replace(":", "").strip()
#             if cleaned:
#                 return cleaned
#     except Exception:
#         pass

#     return ""


# def extract_brand(page) -> str:
#     selectors = [
#         "[class*='brand'] a",
#         "a[href*='/brand/']",
#         "a[href*='manufacturer']",
#         ".product-info-main a[href*='brand']",
#     ]

#     try:
#         for selector in selectors:
#             loc = page.locator(selector)
#             count = min(loc.count(), 8)
#             for i in range(count):
#                 text = clean_text(loc.nth(i).inner_text())
#                 if text and text.lower() not in {"shop by brands", "brands"}:
#                     return text
#     except Exception:
#         pass

#     return ""


# def extract_price(page) -> str:
#     try:
#         texts = page.locator("[class*='price']").all_inner_texts()
#         for text in texts:
#             price = clean_price(text)
#             if price:
#                 return price
#     except Exception:
#         pass
#     return ""


# def extract_images(page, base_url: str):
#     images = []

#     selectors = [
#         "img[src*='catalog/product']",
#         ".product.media img",
#         ".fotorama__stage img",
#         ".fotorama img",
#     ]

#     for selector in selectors:
#         try:
#             loc = page.locator(selector)
#             count = loc.count()
#             for i in range(count):
#                 src = loc.nth(i).get_attribute("src")
#                 if src and "catalog/product" in src:
#                     images.append(urljoin(base_url, src))
#         except Exception:
#             continue

#     return unique_list(images)


# def extract_documents(page, base_url: str):
#     documents = []

#     selectors = [
#         "a[href$='.pdf']",
#         "a[href*='.pdf?']",
#     ]

#     for selector in selectors:
#         try:
#             loc = page.locator(selector)
#             count = loc.count()
#             for i in range(count):
#                 href = loc.nth(i).get_attribute("href")
#                 if href:
#                     full_url = urljoin(base_url, href)
#                     documents.append(full_url)
#         except Exception:
#             continue

#     return unique_list(documents)


# def extract_specifications(page):
#     specs = {}

#     # Table-based specs
#     try:
#         tables = page.locator("table")
#         for t in range(tables.count()):
#             rows = tables.nth(t).locator("tr")
#             for i in range(rows.count()):
#                 cols = rows.nth(i).locator("th, td").all_inner_texts()
#                 cols = [clean_text(c) for c in cols if clean_text(c)]
#                 if len(cols) == 2:
#                     key, value = cols
#                     if key and value and len(key) < 180:
#                         specs[key] = value
#     except Exception:
#         pass

#     # Definition-list specs
#     try:
#         dts = page.locator("dt")
#         dds = page.locator("dd")
#         if dts.count() == dds.count() and dts.count() > 0:
#             for i in range(dts.count()):
#                 key = clean_text(dts.nth(i).inner_text())
#                 value = clean_text(dds.nth(i).inner_text())
#                 if key and value:
#                     specs[key] = value
#     except Exception:
#         pass

#     return specs


# # =====================================
# # PROJECT-SAFE RECORD BUILDER
# # =====================================

# def build_project_record(page, url: str):
#     """
#     Final schema meant to be safe for your project.
#     """
#     if not is_probable_product_page(page):
#         return None

#     product_name = extract_product_name(page)
#     if not product_name:
#         return None

#     breadcrumbs = extract_breadcrumbs(page)
#     brand = extract_brand(page)
#     sku = extract_sku(page)
#     price = extract_price(page)
#     images = extract_images(page, url)
#     documents = extract_documents(page, url)
#     specifications = extract_specifications(page)

#     # Final safety score
#     signals = 0
#     if sku:
#         signals += 1
#     if price:
#         signals += 1
#     if images:
#         signals += 1
#     if specifications:
#         signals += 1

#     if signals < 2:
#         return None

#     product_url = normalize_url(url)
#     product_id = sku or slugify(product_name) or slugify(product_url)

#     record = {
#         "record_type": "product",
#         "id": product_id,
#         "product_name": product_name,
#         "slug": slugify(product_name),
#         "brand": brand,
#         "sku": sku,
#         "price": price,  # keep as string numeric for easy frontend parsing
#         "currency": "INR" if price else "",
#         "category": clean_text(breadcrumbs["category"]),
#         "subcategory": clean_text(breadcrumbs["subcategory"]),
#         "child_category": clean_text(breadcrumbs["child_category"]),
#         "product_url": product_url,
#         "images": images,
#         "documents": documents,
#         "specifications": specifications,
#     }

#     return record


# # =====================================
# # MAIN SCRAPER
# # =====================================

# def scrape():
#     existing_products = load_json_list(OUTPUT_FILE)
#     existing_by_url = {
#         normalize_url(item.get("product_url", "")): item
#         for item in existing_products
#         if item.get("product_url")
#     }

#     failed_records = load_json_list(FAILED_URLS_FILE)

#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=HEADLESS)
#         page = browser.new_page(viewport={"width": 1440, "height": 2200})

#         all_links = []

#         for category_url in CATEGORY_URLS:
#             try:
#                 category_links = collect_all_product_links(page, category_url)
#                 all_links.extend(category_links)
#             except Exception as e:
#                 print(f"Failed category collection: {category_url} -> {e}")

#         all_links = unique_list([normalize_url(link) for link in all_links])
#         print(f"\nTotal unique product links discovered: {len(all_links)}")

#         new_saved = 0
#         skipped_existing = 0

#         for idx, product_url in enumerate(all_links, start=1):
#             print(f"\n[{idx}/{len(all_links)}] Processing: {product_url}")

#             if product_url in existing_by_url:
#                 print("Skipping existing record")
#                 skipped_existing += 1
#                 continue

#             try:
#                 page.goto(product_url, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")
#                 page.wait_for_timeout(1200)

#                 record = build_project_record(page, product_url)
#                 if record:
#                     existing_products.append(record)
#                     existing_by_url[product_url] = record
#                     new_saved += 1
#                     print(f"Saved: {record['product_name']}")
#                     save_json(OUTPUT_FILE, existing_products)
#                 else:
#                     print("Skipped: not a valid product detail page")

#             except Exception as e:
#                 print(f"Failed: {product_url} -> {e}")
#                 append_failed(failed_records, product_url, e)

#             time.sleep(WAIT_BETWEEN_REQUESTS)

#         browser.close()

#     print("\n=====================================")
#     print("Finished")
#     print(f"New records saved: {new_saved}")
#     print(f"Skipped existing: {skipped_existing}")
#     print(f"Total records in output: {len(existing_products)}")
#     print(f"Output file: {OUTPUT_FILE}")
#     print(f"Failed URLs file: {FAILED_URLS_FILE}")
#     print("=====================================")


# if __name__ == "__main__":
#     scrape()


# import json
# import re
# import time
# from urllib.parse import urljoin, urlparse
# from playwright.sync_api import sync_playwright

# # =====================================
# # ROOT CATEGORY URLS
# # =====================================

# ROOT_CATEGORY_URLS = [
#     "https://www.eleczo.com/wiring-devices/switch.html",
#     "https://www.eleczo.com/wiring-devices/bell-push-switches.html",
#     "https://www.eleczo.com/wiring-devices/gang-switches.html",
#     "https://www.eleczo.com/wiring-devices/socket.html",
#     "https://www.eleczo.com/wiring-devices/fan-regulators-dimmers.html",
#     "https://www.eleczo.com/wiring-devices/light-dimmers.html",
#     "https://www.eleczo.com/wiring-devices/cover-plates.html",
#     "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/concealed-box.html",
#     "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/surface-mounting-box.html",
#     "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/plexo-box.html",
#     "https://www.eleczo.com/wiring-devices/telephone-information-outlet.html",
#     "https://www.eleczo.com/wiring-devices/audio-video-sockets.html",
#     "https://www.eleczo.com/wiring-devices/foot-light.html",
#     "https://www.eleczo.com/wiring-devices/doorbells.html",
#     "https://www.eleczo.com/wiring-devices/spike-busters.html",
#     "https://www.eleczo.com/wiring-devices/tv-outlet.html",
#     "https://www.eleczo.com/wiring-devices/usb-outlet.html",
#     "https://www.eleczo.com/wiring-devices/blank-plates.html",
#     "https://www.eleczo.com/wiring-devices/hotel-hospitality.html",
#     "https://www.eleczo.com/wiring-devices/pop-up-box-and-accessories.html",
#     "https://www.eleczo.com/wiring-devices/motor-starter.html",
#     "https://www.eleczo.com/wiring-devices/modular-mcb.html",
#     "https://www.eleczo.com/wiring-devices/automation.html",
#     "https://www.eleczo.com/wiring-devices/plugs-and-connectors.html"
# ]

# OUTPUT_FILE = "products.json"

# HEADLESS = True
# PAGE_TIMEOUT = 60000


# # =====================================
# # HELPERS
# # =====================================

# def clean_text(text):
#     if not text:
#         return ""
#     return re.sub(r"\s+", " ", text).strip()


# def clean_price(text):
#     if not text:
#         return ""

#     match = re.search(r"(\d+(?:,\d+)*(?:\.\d+)?)", text)

#     if match:
#         return match.group(1).replace(",", "")

#     return ""


# def unique_list(items):
#     return list(dict.fromkeys(items))


# def normalize_url(url):
#     parsed = urlparse(url)
#     parsed = parsed._replace(query="", fragment="")
#     return parsed.geturl().rstrip("/")


# # =====================================
# # CATEGORY DISCOVERY
# # =====================================

# def discover_categories(page, root_url):

#     print("\nDiscovering categories from:", root_url)

#     page.goto(root_url, timeout=PAGE_TIMEOUT)
#     page.wait_for_timeout(2000)

#     links = page.evaluate("""
#         Array.from(document.querySelectorAll("a[href*='.html']"))
#             .map(a => a.href)
#     """)

#     categories = []

#     for link in links:

#         url = normalize_url(link)

#         if root_url.split(".com/")[1].split("/")[0] in url:
#             categories.append(url)

#     categories = unique_list(categories)

#     print("Categories discovered:", len(categories))

#     return categories


# # =====================================
# # PRODUCT LINKS
# # =====================================

# def collect_product_links(page, category_url):

#     print("\nCollecting products from:", category_url)

#     page.goto(category_url, timeout=PAGE_TIMEOUT)
#     page.wait_for_timeout(2000)

#     links = page.evaluate("""
#         Array.from(document.querySelectorAll("a.product-item-link"))
#             .map(a => a.href)
#     """)

#     links = unique_list(links)

#     print("Products found:", len(links))

#     return links


# # =====================================
# # PRODUCT SCRAPER
# # =====================================

# def scrape_product(page, url):

#     try:
#         page.goto(url, timeout=PAGE_TIMEOUT)
#     except:
#         return None

#     try:
#         name = clean_text(page.locator("h1").first.inner_text())
#     except:
#         return None

#     price = ""

#     try:
#         price_text = page.locator("[class*='price']").first.inner_text()
#         price = clean_price(price_text)
#     except:
#         pass

#     images = []

#     try:
#         imgs = page.evaluate("""
#             Array.from(document.querySelectorAll("img[src*='catalog/product']"))
#                 .map(img => img.src)
#         """)

#         images = unique_list(imgs)

#     except:
#         pass

#     specs = {}

#     try:
#         rows = page.locator("table tr").all()

#         for r in rows:

#             cols = r.locator("td").all_inner_texts()

#             if len(cols) == 2:
#                 specs[clean_text(cols[0])] = clean_text(cols[1])

#     except:
#         pass

#     return {
#         "product_name": name,
#         "price": price,
#         "product_url": url,
#         "images": images,
#         "specifications": specs
#     }


# # =====================================
# # MAIN SCRAPER
# # =====================================

# def scrape():

#     products = []

#     with sync_playwright() as p:

#         browser = p.chromium.launch(headless=HEADLESS)

#         page = browser.new_page()

#         all_categories = []

#         for root in ROOT_CATEGORY_URLS:

#             cats = discover_categories(page, root)

#             all_categories.extend(cats)

#         all_categories = unique_list(all_categories)

#         print("\nTotal categories:", len(all_categories))

#         all_product_links = []

#         for category in all_categories:

#             links = collect_product_links(page, category)

#             all_product_links.extend(links)

#         all_product_links = unique_list(all_product_links)

#         print("\nTotal product pages:", len(all_product_links))

#         for url in all_product_links:

#             print("Scraping:", url)

#             product = scrape_product(page, url)

#             if product:
#                 products.append(product)

#                 with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
#                     json.dump(products, f, indent=2)

#         browser.close()

#     print("\nScraping completed")
#     print("Products saved:", len(products))


# # =====================================
# # RUN
# # =====================================

# if __name__ == "__main__":
#     scrape()









import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qsl, urlencode

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# =====================================
# CONFIG
# =====================================

CATEGORY_URLS = [
    # "https://www.eleczo.com/wiring-devices/switch.html",
    # "https://www.eleczo.com/wiring-devices/bell-push-switches.html",
    # "https://www.eleczo.com/wiring-devices/gang-switches.html",
    # "https://www.eleczo.com/wiring-devices/socket.html",
    # "https://www.eleczo.com/wiring-devices/fan-regulators-dimmers.html",
    # "https://www.eleczo.com/wiring-devices/light-dimmers.html",
    # "https://www.eleczo.com/wiring-devices/cover-plates.html",
    # "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/concealed-box.html",
    # "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/surface-mounting-box.html",
    # "https://www.eleczo.com/wiring-devices/concealed-surface-mounting-boxes/plexo-box.html",
    # "https://www.eleczo.com/wiring-devices/telephone-information-outlet.html",
    "https://www.eleczo.com/wiring-devices/audio-video-sockets.html",
    "https://www.eleczo.com/wiring-devices/foot-light.html",
    "https://www.eleczo.com/wiring-devices/doorbells.html",
    "https://www.eleczo.com/wiring-devices/spike-busters.html",
    "https://www.eleczo.com/wiring-devices/tv-outlet.html",
    "https://www.eleczo.com/wiring-devices/usb-outlet.html",
    "https://www.eleczo.com/wiring-devices/blank-plates.html",
    "https://www.eleczo.com/wiring-devices/hotel-hospitality.html",
    "https://www.eleczo.com/wiring-devices/pop-up-box-and-accessories.html",
    "https://www.eleczo.com/wiring-devices/motor-starter.html",
    "https://www.eleczo.com/wiring-devices/modular-mcb.html",
    "https://www.eleczo.com/wiring-devices/automation.html",
    "https://www.eleczo.com/wiring-devices/plugs-and-connectors.html"

]

OUTPUT_FILE = "products.json"
FAILED_URLS_FILE = "failed_urls.json"
DISCOVERED_BRANCHES_FILE = "discovered_branches.json"

HEADLESS = True
PAGE_TIMEOUT = 60000
WAIT_BETWEEN_REQUESTS = 0.6
LISTING_WAIT_MS = 1800
DETAIL_WAIT_MS = 1200
MAX_PAGES_PER_BRANCH = 200

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

# =====================================
# HELPERS
# =====================================

def clean_text(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def clean_price(text: str) -> str:
    if not text:
        return ""
    match = re.search(r"(\d+(?:,\d+)*(?:\.\d+)?)", text)
    return match.group(1).replace(",", "") if match else ""


def slugify(text: str) -> str:
    text = clean_text(text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def normalize_url(url: str, keep_query: bool = False) -> str:
    if not url:
        return ""
    parsed = urlparse(url)
    parsed = parsed._replace(fragment="")
    if not keep_query:
        parsed = parsed._replace(query="")
    return parsed.geturl().rstrip("/")


def unique_list(items):
    seen = set()
    result = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            result.append(item)
    return result


def safe_get_text(locator, index=0):
    try:
        if locator.count() > index:
            return clean_text(locator.nth(index).inner_text())
    except Exception:
        pass
    return ""


def load_json_list(filepath: str):
    path = Path(filepath)
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_json(filepath: str, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def append_failed(failed_records, url: str, error: str):
    failed_records.append({
        "url": url,
        "error": str(error),
    })
    save_json(FAILED_URLS_FILE, failed_records)


def goto_page(page, url: str):
    page.goto(url, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")
    page.wait_for_timeout(2000)


def scroll_page(page, steps=3, delay_ms=600):
    for _ in range(steps):
        try:
            page.mouse.wheel(0, 2500)
            page.wait_for_timeout(delay_ms)
        except Exception:
            break


def build_paginated_url(base_url: str, page_num: int) -> str:
    parsed = urlparse(base_url)
    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query_params["p"] = str(page_num)
    new_query = urlencode(query_params)
    updated = parsed._replace(query=new_query, fragment="")
    return updated.geturl().rstrip("/")


def extract_page_number(url: str) -> int:
    try:
        parsed = urlparse(url)
        query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        value = query_params.get("p")
        if value and str(value).isdigit():
            return int(value)
    except Exception:
        pass
    return 1


# =====================================
# URL / PAGE FILTERS
# =====================================

def is_blocked_url(url: str) -> bool:
    lower = url.lower()
    blocked_parts = [
        "about-us",
        "privacy",
        "terms",
        "contact",
        "wishlist",
        "checkout",
        "cart",
        "login",
        "register",
        "customer",
        "account",
        "returns",
        "faq",
        "blog",
        "track-order",
        "brand",
        "all-categories",
        "exchange-and-return",
        "shipping-policy",
        "privacy-policy",
        "shop-by-brands",
        "terms-of-use",
        "enable-cookies",
        "grievance",
        "price-list",
        "technical-data-sheet",
    ]
    return any(part in lower for part in blocked_parts)


def is_probable_branch_url(url: str, root_url: str) -> bool:
    if not url or is_blocked_url(url):
        return False

    if not url.lower().endswith(".html"):
        return False

    root_path = urlparse(root_url).path.replace(".html", "")
    current_path = urlparse(url).path.replace(".html", "")

    if current_path == root_path:
        return True

    if current_path.startswith(root_path + "/"):
        return True

    return False


def is_probable_product_page(page) -> bool:
    try:
        h1 = safe_get_text(page.locator("h1"))
        if not h1:
            return False

        bad_titles = {
            "About Us",
            "All Categories",
            "Shop by Brands",
            "Brands",
        }
        if h1 in bad_titles:
            return False

        signals = 0

        if h1:
            signals += 1

        try:
            if page.locator("[class*='price']").count() > 0:
                signals += 1
        except Exception:
            pass

        try:
            if page.locator("[itemprop='sku']").count() > 0 or page.locator("text=SKU").count() > 0:
                signals += 1
        except Exception:
            pass

        try:
            if page.locator(".product.media img, .fotorama__stage img").count() > 0:
                signals += 1
        except Exception:
            pass

        try:
            if page.locator("table").count() > 0 or page.locator("dt").count() > 0:
                signals += 1
        except Exception:
            pass

        return signals >= 3
    except Exception:
        return False

# =====================================
# BRANCH DISCOVERY
# =====================================

def discover_child_categories(page, root_url: str):
    print(f"\nDiscovering branch categories from: {root_url}")

    discovered = [normalize_url(root_url)]

    try:
        goto_page(page, root_url)
        scroll_page(page, steps=2, delay_ms=500)
    except Exception as e:
        print(f"Failed to open branch root: {root_url} -> {e}")
        return discovered

    try:
        hrefs = page.evaluate("""
            Array.from(document.querySelectorAll("a[href*='.html']"))
                .map(a => a.href)
                .filter(Boolean)
        """)
    except Exception as e:
        print(f"Failed to read branch links: {root_url} -> {e}")
        return discovered

    for href in hrefs:
        full = normalize_url(urljoin(root_url, href))
        if is_probable_branch_url(full, root_url):
            discovered.append(full)

    discovered = unique_list(discovered)
    print(f"Branch pages discovered: {len(discovered)}")
    return discovered

# =====================================
# LISTING SCRAPING
# =====================================

def collect_product_links_from_current_page(page, base_url: str):
    links = []

    selectors = [
        "a.product-item-link",
        ".product-item a[href*='.html']",
        ".product-item-info a[href*='.html']",
        ".products-grid a[href*='.html']",
        ".product-items a[href*='.html']",
        "ol.products li a[href*='.html']",
    ]

    for selector in selectors:
        try:
            hrefs = page.evaluate(f"""
                Array.from(document.querySelectorAll("{selector}"))
                    .map(a => a.href)
                    .filter(Boolean)
            """)
            for href in hrefs:
                full_url = normalize_url(urljoin(base_url, href))

                if not full_url.endswith(".html"):
                    continue

                if is_blocked_url(full_url):
                    continue

                links.append(full_url)
        except Exception:
            continue

    return unique_list(links)


def get_next_page_url(page, current_url: str, current_page_num: int):
    current_url = normalize_url(current_url, keep_query=True)

    # 1. Strong selector: Magento next button
    try:
        next_button = page.locator("a.action.next")
        if next_button.count() > 0:
            href = next_button.first.get_attribute("href")
            if href:
                next_url = normalize_url(urljoin(current_url, href), keep_query=True)
                next_num = extract_page_number(next_url)
                if next_num > current_page_num:
                    return next_url
    except Exception:
        pass

    # 2. rel=next
    try:
        rel_next = page.locator("link[rel='next']")
        if rel_next.count() > 0:
            href = rel_next.first.get_attribute("href")
            if href:
                next_url = normalize_url(urljoin(current_url, href), keep_query=True)
                next_num = extract_page_number(next_url)
                if next_num > current_page_num:
                    return next_url
    except Exception:
        pass

    # 3. Fallback from numeric pagination anchors only
    try:
        hrefs = page.evaluate("""
            Array.from(document.querySelectorAll(".pages a, .pagination a"))
                .map(a => a.href || a.getAttribute("href"))
                .filter(Boolean)
        """)
        candidates = []
        for href in hrefs:
            next_url = normalize_url(urljoin(current_url, href), keep_query=True)
            next_num = extract_page_number(next_url)
            if next_num > current_page_num:
                candidates.append((next_num, next_url))

        if candidates:
            candidates.sort(key=lambda x: x[0])
            return candidates[0][1]
    except Exception:
        pass

    # 4. Safe fallback
    next_page = current_page_num + 1
    if next_page > MAX_PAGES_PER_BRANCH:
        return None
    return build_paginated_url(current_url, next_page)


def collect_all_product_links(page, category_url: str):
    visited_listing_pages = set()
    all_product_links = []
    previous_page_links = set()

    page_num = extract_page_number(category_url)
    next_url = normalize_url(category_url, keep_query=True)

    while (
        next_url
        and next_url not in visited_listing_pages
        and page_num <= MAX_PAGES_PER_BRANCH
    ):
        visited_listing_pages.add(next_url)
        print(f"\nOpening listing page: {next_url}")

        try:
            goto_page(page, next_url)
            scroll_page(page, steps=3, delay_ms=500)
            page.wait_for_timeout(LISTING_WAIT_MS)
        except PlaywrightTimeoutError:
            print(f"Timeout while opening listing page: {next_url}")
            break
        except Exception as e:
            print(f"Failed listing page: {next_url} -> {e}")
            break

        current_links = collect_product_links_from_current_page(page, next_url)
        current_links_set = set(current_links)

        print(f"Products on this page: {len(current_links)}")

        if len(current_links) == 0:
            print("Stopping: empty listing page")
            break

        if current_links_set == previous_page_links:
            print("Stopping: duplicate pagination detected")
            break

        before_count = len(all_product_links)
        all_product_links.extend(current_links)
        all_product_links = unique_list(all_product_links)
        after_count = len(all_product_links)

        if after_count == before_count:
            print("Stopping: no new unique products added")
            break

        candidate_next = get_next_page_url(page, next_url, page_num)
        candidate_next = normalize_url(candidate_next, keep_query=True) if candidate_next else None
        print(f"Next page candidate: {candidate_next}")

        if not candidate_next:
            break

        candidate_num = extract_page_number(candidate_next)

        if candidate_next in visited_listing_pages:
            print("Stopping: next page already visited")
            break

        if candidate_num <= page_num:
            print("Stopping: next page number did not increase")
            break

        previous_page_links = current_links_set
        page_num = candidate_num
        next_url = candidate_next
        time.sleep(WAIT_BETWEEN_REQUESTS)

    print(f"Total collected for branch: {category_url} = {len(all_product_links)}")
    return all_product_links

# =====================================
# DETAIL EXTRACTION
# =====================================

def extract_breadcrumbs(page):
    data = {
        "category": "",
        "subcategory": "",
        "child_category": "",
    }

    try:
        crumbs = page.locator(".breadcrumbs a, .breadcrumbs strong").all_inner_texts()
        crumbs = [clean_text(c) for c in crumbs if clean_text(c)]

        if len(crumbs) >= 4 and crumbs[1].lower() == "all categories":
            data["category"] = crumbs[2] if len(crumbs) > 2 else ""
            data["subcategory"] = crumbs[3] if len(crumbs) > 3 else ""
            data["child_category"] = crumbs[4] if len(crumbs) > 4 else ""
        else:
            data["category"] = crumbs[1] if len(crumbs) > 1 else ""
            data["subcategory"] = crumbs[2] if len(crumbs) > 2 else ""
            data["child_category"] = crumbs[3] if len(crumbs) > 3 else ""
    except Exception:
        pass

    return data


def extract_product_name(page) -> str:
    return safe_get_text(page.locator("h1"))


def extract_sku(page) -> str:
    try:
        sku = safe_get_text(page.locator("[itemprop='sku']"))
        if sku:
            return sku
    except Exception:
        pass

    try:
        texts = page.locator("text=SKU").all_inner_texts()
        for text in texts:
            cleaned = clean_text(text).replace("SKU", "").replace(":", "").strip()
            if cleaned:
                return cleaned
    except Exception:
        pass

    return ""


def extract_brand(page) -> str:
    selectors = [
        "[class*='brand'] a",
        "a[href*='/brand/']",
        "a[href*='manufacturer']",
        ".product-info-main a[href*='brand']",
    ]

    try:
        for selector in selectors:
            loc = page.locator(selector)
            count = min(loc.count(), 8)
            for i in range(count):
                text = clean_text(loc.nth(i).inner_text())
                if text and text.lower() not in {"shop by brands", "brands"}:
                    return text
    except Exception:
        pass

    return ""


def extract_price(page) -> str:
    try:
        texts = page.locator("[class*='price']").all_inner_texts()
        for text in texts:
            price = clean_price(text)
            if price:
                return price
    except Exception:
        pass
    return ""


def extract_images(page, base_url: str):
    images = []

    selectors = [
        ".product.media img",
        ".fotorama__stage img",
    ]

    for selector in selectors:
        try:
            srcs = page.evaluate(f"""
                Array.from(document.querySelectorAll("{selector}"))
                    .map(img => img.getAttribute("src"))
                    .filter(Boolean)
            """)
            for src in srcs:
                full = urljoin(base_url, src)
                lower = full.lower()

                if "catalog/product" not in lower:
                    continue

                if any(x in lower for x in ["small_image", "thumbnail", "swatch", "placeholder", "logo"]):
                    continue

                images.append(full)
        except Exception:
            continue

    return unique_list(images)


def extract_documents(page, base_url: str):
    documents = []

    selectors = [
        "a[href$='.pdf']",
        "a[href*='.pdf?']",
        "a[href*='/file/']",
    ]

    for selector in selectors:
        try:
            hrefs = page.evaluate(f"""
                Array.from(document.querySelectorAll("{selector}"))
                    .map(a => a.href)
                    .filter(Boolean)
            """)
            for href in hrefs:
                full_url = urljoin(base_url, href)
                if ".pdf" in full_url.lower() or "/file/" in full_url.lower():
                    documents.append(full_url)
        except Exception:
            continue

    return unique_list(documents)


def extract_specifications(page):
    specs = {}

    try:
        tables = page.locator("table")
        for t in range(tables.count()):
            rows = tables.nth(t).locator("tr")
            for i in range(rows.count()):
                cols = rows.nth(i).locator("th, td").all_inner_texts()
                cols = [clean_text(c) for c in cols if clean_text(c)]
                if len(cols) == 2:
                    key, value = cols
                    if key.strip() and value.strip():
                        specs[key] = value
    except Exception:
        pass

    try:
        dts = page.locator("dt")
        dds = page.locator("dd")
        if dts.count() == dds.count() and dts.count() > 0:
            for i in range(dts.count()):
                key = clean_text(dts.nth(i).inner_text())
                value = clean_text(dds.nth(i).inner_text())
                if key.strip() and value.strip():
                    specs[key] = value
    except Exception:
        pass

    return specs

# =====================================
# PROJECT-SAFE RECORD BUILDER
# =====================================

def build_project_record(page, url: str):
    if not is_probable_product_page(page):
        return None

    product_name = extract_product_name(page)
    if not product_name:
        return None

    breadcrumbs = extract_breadcrumbs(page)
    brand = extract_brand(page)
    sku = extract_sku(page)
    price = extract_price(page)
    images = extract_images(page, url)
    documents = extract_documents(page, url)
    specifications = extract_specifications(page)

    signals = 0
    if sku:
        signals += 1
    if price:
        signals += 1
    if images:
        signals += 1
    if specifications:
        signals += 1

    if signals < 2:
        return None

    product_url = normalize_url(url)
    product_id = sku or slugify(product_name) or slugify(product_url)

    record = {
        "record_type": "product",
        "id": product_id,
        "product_name": product_name,
        "slug": slugify(product_name),
        "brand": brand,
        "sku": sku,
        "price": price,
        "currency": "INR" if price else "",
        "category": clean_text(breadcrumbs["category"]),
        "subcategory": clean_text(breadcrumbs["subcategory"]),
        "child_category": clean_text(breadcrumbs["child_category"]),
        "product_url": product_url,
        "images": images,
        "documents": documents,
        "specifications": specifications,
    }

    return record

# =====================================
# MAIN SCRAPER
# =====================================

def scrape():
    existing_products = load_json_list(OUTPUT_FILE)
    existing_by_url = {
        normalize_url(item.get("product_url", "")): item
        for item in existing_products
        if item.get("product_url")
    }

    failed_records = load_json_list(FAILED_URLS_FILE)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context(
            user_agent=USER_AGENT,
            viewport={"width": 1440, "height": 2200},
            locale="en-IN",
        )
        page = context.new_page()

        all_branch_urls = []

        for category_url in CATEGORY_URLS:
            try:
                branch_urls = discover_child_categories(page, category_url)
                all_branch_urls.extend(branch_urls)
                all_branch_urls = unique_list(all_branch_urls)
                save_json(DISCOVERED_BRANCHES_FILE, all_branch_urls)
            except Exception as e:
                print(f"Failed branch discovery: {category_url} -> {e}")

        print(f"\nTotal discovered branch pages: {len(all_branch_urls)}")

        new_saved = 0
        skipped_existing = 0

        for branch_url in all_branch_urls:
            try:
                product_links = collect_all_product_links(page, branch_url)
            except Exception as e:
                print(f"Failed category collection: {branch_url} -> {e}")
                continue

            for idx, product_url in enumerate(product_links, start=1):
                print(f"\nProcessing from branch {branch_url}")
                print(f"[{idx}/{len(product_links)}] {product_url}")

                normalized_product_url = normalize_url(product_url)

                if normalized_product_url in existing_by_url:
                    print("Skipping existing record")
                    skipped_existing += 1
                    continue

                try:
                    goto_page(page, product_url)
                    page.wait_for_timeout(DETAIL_WAIT_MS)

                    record = build_project_record(page, product_url)
                    if record:
                        existing_products.append(record)
                        existing_by_url[normalized_product_url] = record
                        new_saved += 1
                        print(f"Saved: {record['product_name']}")

                        # immediate save after each valid product
                        save_json(OUTPUT_FILE, existing_products)
                    else:
                        print("Skipped: not a valid product detail page")

                except Exception as e:
                    print(f"Failed: {product_url} -> {e}")
                    append_failed(failed_records, product_url, e)

                time.sleep(WAIT_BETWEEN_REQUESTS)

        context.close()
        browser.close()

    print("\n=====================================")
    print("Finished")
    print(f"New records saved: {new_saved}")
    print(f"Skipped existing: {skipped_existing}")
    print(f"Total records in output: {len(existing_products)}")
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Failed URLs file: {FAILED_URLS_FILE}")
    print(f"Discovered branches file: {DISCOVERED_BRANCHES_FILE}")
    print("=====================================")


if __name__ == "__main__":
    scrape()