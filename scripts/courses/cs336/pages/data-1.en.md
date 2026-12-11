> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 13 (Data sources and datasets, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 13: Data I — Sources, Corpora, and Licensing

Scaling laws tell you how many tokens to feed; this lecture asks where the tokens come from and whether you may use them. Three basic questions about pretraining data — is there enough of it, is it good enough, and is it legal — map onto the three stops of this lecture: the web-scale Common Crawl crawl, curated sources such as Wikipedia and code, and the public datasets that organize them. Licensing is not a footnote: the two most useful curated sources both carry a share-alike clause, and that constrains what you can do with the trained model.

### Common Crawl: petabyte scale, full of noise

Common Crawl is a non-profit that has been crawling the web and releasing the data for free since 2008; the corpus is now petabyte-scale, published in monthly snapshots (named like CC-MAIN-2026-47). Each snapshot stores three formats for the same pages: WARC holds the raw HTTP responses (complete HTML source), WAT the extracted metadata, and WET the plain text produced by the official pipeline.

The obstacle to using it for pretraining is quality: web snapshots mix boilerplate, navigation, ads, machine-generated junk, and massive duplication. No modern dataset uses Common Crawl raw — every one of them is "Common Crawl plus a cleaning pipeline": the RefinedWeb authors found that the official WET files retain navigation menus and other noise, and chose to re-extract main text from the WARC files with trafilatura instead; that re-extraction route has since become the industry default.

### Curated sources: Wikipedia, StackExchange, books, and code

"Curated" means small-volume, high-density, quality-controlled sources. Wikipedia is the cleanest of them: regular dumps, many languages, well-formed text, licensed CC BY-SA. StackExchange is high-quality question answering, especially valuable after filtering by votes, and also CC BY-SA — note that the two most useful sources both carry the share-alike clause; see the pitfalls below. Books cut both ways: public-domain books (Gutenberg) are freely usable, while corpora like Books3, scraped from a pirated library, are copyright-sensitive; both The Pile and LLaMA included Books3, and it is now a recurring guest in data litigation. Code comes from GitHub, with the convention of license filtering: LLaMA kept only repositories under the permissive Apache, BSD, and MIT licenses.

How to mix curated sources with the web? The LLaMA paper's mixture is the template everyone copies: CommonCrawl 67%, C4 15%, GitHub 4.5%, Wikipedia 4.5%, books 4.5%, ArXiv 2.5%, StackExchange 2%, about 1.4 trillion tokens in total. Curated sources are under a fifth of the mixture yet contribute a disproportionate share of capability — which explains the enthusiasm for replicating the recipe.

### Case studies: from The Pile to FineWeb

Public datasets evolved along two directions. The Pile (2021, 825 GiB, 22 subsets) established the value of multi-source mixing, with academic and professional sources prominently represented; RedPajama-V1 reproduced the LLaMA recipe faithfully, while RedPajama-V2 turned to web-only: roughly 100 trillion tokens of raw, unfiltered text with more than 40 quality signals attached, handing the filtering decisions to the user along with the raw material.

The other camp claims the web alone suffices: RefinedWeb filtered and deduplicated about 5 trillion tokens out of Common Crawl (releasing 600 billion of them), showing that carefully cleaned web data can train models that beat The Pile mixture; Dolma (3 trillion tokens, built for OLMo) stands out for its fully documented pipeline — where every bucket comes from and how it was cleaned is reproducible; Hugging Face's FineWeb, with 15 trillion tokens (GPT-2 tokenizer) and large-scale ablations, systematically swept every knob of web cleaning. Datasets evolved from one-off artifacts into platforms for sustained experimentation.

### From HTML to main text: extraction is harder than it looks

In raw HTML, the main text is often a small island in markup, navigation, ads, footers, and template boilerplate. Extractors (trafilatura, resiliparse, and the like) must decide which blocks are main content: link-dense blocks are usually navigation, highly repeated ones templates, isolated short blocks ads. Misjudging cuts both ways: lose the body text, or let template sentences into the corpus — the model then learns junk rather than language. A toy example demonstrates the step:

```python
# From raw HTML to main text: drop nav/ad/footer blocks, keep the article
import re
html_doc = (
    '<html><head><title>example.com</title></head><body>'
    '<nav><a href="/">Home</a> <a href="/about">About</a> <a href="/login">Login</a></nav>'
    '<div class="ad">Buy Now! 50% OFF! Buy Now! 50% OFF!</div>'
    '<article><p>A transformer layer maps token sequences to token sequences.</p>'
    '<p>Each attention head scores queries against keys, then mixes values.</p></article>'
    '<footer>Copyright 2026 example.com | Copyright 2026 example.com</footer>'
    '</body></html>'
)
def extract_text(html_doc):
    # keep only paragraph-level content, strip tags inside, collapse whitespace
    paras = re.findall(r"<p>(.*?)</p>", html_doc, re.S)
    text = " ".join(re.sub(r"<[^>]+>", "", p) for p in paras)
    return re.sub(r"\s+", " ", text).strip()
main_text = extract_text(html_doc)
raw_len, main_len = len(html_doc), len(main_text)
print(f"raw {raw_len} bytes -> main text {main_len} bytes ({100*main_len/raw_len:.1f}%)")
# raw 439 bytes -> main text 128 bytes (29.2%)
print(main_text)
# A transformer layer maps token sequences to token sequences. Each attention head scores queries against keys, then mixes values.
```

In the toy page, 439 bytes of raw HTML yield 128 bytes of main text (29.2%); navigation, ads, and footer are all discarded. Real pages often have an even lower text fraction. And extraction is only the first gate: the extracted text still passes language identification, quality filtering, and deduplication — the subject of Data II.

### Common pitfalls

- **Treating licensing as a detail**: Wikipedia and StackExchange are both CC BY-SA; attribution and share-alike obligations propagate to derivative works, and whether model weights count as derivative works is still disputed — pass legal review before commercial use, not remediation after takedowns.
- **Chasing scale over quality and mixture**: training on raw Common Crawl teaches the model mostly web noise; curated sources are under a fifth of the mixture yet contribute a disproportionate share of capability.
- **Template text surviving extraction**: navigation sentences, cookie banners, and comment sections leak into the corpus, and cross-document deduplication cannot catch them (each page's template sentences differ); sample and read before shipping.
- **Equating "publicly accessible" with "free to use"**: being browsable does not make a page legal to copy into a commercial training set; corpora from pirated libraries are especially untouchable.
- **Non-reproducible snapshots**: Common Crawl changes monthly, and one pipeline edit changes everything downstream; a dataset without recorded versions, mixture ratios, and deduplication parameters cannot reproduce its experiments.

### Practice and self-check

Finish [Assignment 4's three tasks](/workspace/cs336/a4-data) in the workspace: exact deduplication, MinHash approximate deduplication, and Gopher-style quality filtering — implement this lecture's cleaning pipeline by hand. The data story spans two lectures: this one covers where data comes from and under which licenses, while [Data II](/courses/cs336/learn/data-2) covers filtering, deduplication, and mixture. First return to [this lecture's item](/courses/cs336/learn/data-1) for the comprehension questions: d1-q1 on what ails Common Crawl and d1-q2 on what CC BY-SA compliance means; answer both before moving on.
