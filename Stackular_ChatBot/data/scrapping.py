from firecrawl import Firecrawl
import time
import re

API_KEY = "fc-9a6681a8c870498488e61be876a4c374"
BASE_URL = "https://www.stackular.com/"

app = Firecrawl(api_key=API_KEY)

visited = set()
to_visit = [BASE_URL]

# 🖼️ Extract image info (logos, company names)
def extract_image_info(text):
    images = re.findall(r'!\[(.*?)\]\((.*?)\)', text)
    extracted = []

    for alt, url in images:
        name = alt.strip()

        # Clean names like "uber-2-1-1.png"
        name = re.sub(r'[-_]\d+', '', name)
        name = name.replace(".png", "").replace(".jpg", "")

        if name and len(name) > 2:
            extracted.append(name)

    return list(set(extracted))  # remove duplicates

# 🧹 Clean text
def clean_text(text):
    if not text:
        return "", []

    image_info = extract_image_info(text)

    # Remove images
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)

    # Remove URLs
    text = re.sub(r'http\S+', '', text)

    # Remove junk
    text = re.sub(r'Loading map\.\.\.', '', text)
    text = re.sub(r'[#>*`]', '', text)

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text)

    return text.strip(), image_info

# ✂️ Smart chunking (sentence-based)
def chunk_text(text, size=500):
    sentences = text.split(". ")
    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) < size:
            current += sentence + ". "
        else:
            chunks.append(current.strip())
            current = sentence + ". "

    if current:
        chunks.append(current.strip())

    return chunks

# 📄 Open TXT file
with open("stackular_chatbot_data.txt", "w", encoding="utf-8") as f:

    all_chunks = []

    while to_visit:
        url = to_visit.pop(0)

        if url in visited:
            continue

        print(f"Scraping: {url}")

        try:
            result = app.scrape(url, formats=["markdown", "links"])
        except Exception as e:
            print(f"Error: {e}")
            continue

        visited.add(url)

        # ✅ Clean + extract images
        content, images = clean_text(result.markdown)
        links = result.links or []

        chunks = chunk_text(content)

        for chunk in chunks:
            all_chunks.append((url, chunk, images))

        # 🔗 Add internal links
        for link in links:
            if "stackular.com" in link and link not in visited:
                to_visit.append(link)

        time.sleep(1)

    # 🚫 Remove duplicate chunks
    seen = set()

    for url, chunk, images in all_chunks:
        if chunk not in seen:
            seen.add(chunk)

            
            f.write(chunk + "\n")

            if images:
                f.write(f"Related entities: {', '.join(images)}\n")

print("✅ DONE! Clean data saved to stackular_chatbot_data.txt")