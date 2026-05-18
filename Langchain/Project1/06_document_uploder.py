import asyncio
from langchain_community.document_loaders import PyPDFLoader

file_path = r"Langchain\test.pdf"
loader = PyPDFLoader(file_path)

async def load_page(): 
    pages = []
    async for page in loader.alazy_load():
        pages.append(page)
    return pages

pages = asyncio.run(load_page())

print(f"{pages[0].metadata}\n")
print(pages[0].page_content)