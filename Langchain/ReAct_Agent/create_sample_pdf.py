"""
create_sample_pdf.py — Generate data/company_report.pdf using PyMuPDF.

Run once before using the agent:
    python create_sample_pdf.py

The PDF contains a realistic fictional TechCorp Annual Report 2024,
designed to be queried by the document_reader tool.
"""
from pathlib import Path
import fitz  # PyMuPDF

OUTPUT = Path(__file__).parent / "data" / "company_report.pdf"

# ─────────────────────────────────────────────────────────────
# PDF CONTENT  (4 pages)
# ─────────────────────────────────────────────────────────────

PAGES: list[tuple[str, list[str]]] = [
    # ── PAGE 1: Executive Summary ──────────────────────────────
    (
        "TechCorp Inc. — Annual Report 2024",
        [
            "EXECUTIVE SUMMARY",
            "",
            "Company Overview",
            "TechCorp Inc. is a global technology company headquartered in San Francisco,",
            "California, founded in 2011. We build cloud infrastructure, AI-powered analytics,",
            "and enterprise workflow software for Fortune 500 companies worldwide.",
            "",
            "CEO Message",
            "2024 was a landmark year for TechCorp. Despite macroeconomic headwinds, we",
            "delivered record revenue of $85.4 million — a 22% increase over 2023 ($70.0M).",
            "Our AI product line now contributes 38% of total revenue, up from 21% in 2023.",
            "",
            "We crossed 5,200 full-time employees (up from 4,100 in 2023), expanded into",
            "three new markets (Brazil, South Korea, and the Netherlands), and launched",
            "two major product upgrades: CloudSync Pro v4.0 and DataGuard AI v2.5.",
            "",
            "The board approved a share buyback of $8 million in Q4 2024.",
            "",
            "— Sarah Chen, CEO & Co-Founder",
        ],
    ),
    # ── PAGE 2: Financial Highlights ───────────────────────────
    (
        "Financial Highlights",
        [
            "FINANCIAL HIGHLIGHTS — FISCAL YEAR 2024",
            "",
            "  Total Revenue            :  $85,400,000",
            "  Total Operating Expenses :  $62,100,000",
            "  Net Profit               :  $23,300,000",
            "  Gross Margin             :  51.3%",
            "  EBITDA                   :  $28,700,000",
            "  Cash & Equivalents (EOY) :  $41,200,000",
            "  Total Assets             : $134,600,000",
            "  Total Liabilities        :  $52,300,000",
            "  Shareholders' Equity     :  $82,300,000",
            "",
            "Quarterly Revenue Breakdown",
            "  Q1 2024  :  $18,900,000",
            "  Q2 2024  :  $20,500,000",
            "  Q3 2024  :  $22,100,000",
            "  Q4 2024  :  $23,900,000",
            "",
            "Revenue by Segment",
            "  Cloud Infrastructure  :  $38,200,000  (44.7%)",
            "  AI Analytics          :  $32,500,000  (38.1%)",
            "  Enterprise Workflow   :  $14,700,000  (17.2%)",
            "",
            "Year-over-Year Comparison",
            "  2022 Revenue :  $51,000,000",
            "  2023 Revenue :  $70,000,000",
            "  2024 Revenue :  $85,400,000",
            "  3-Year CAGR  :  29.5%",
        ],
    ),
    # ── PAGE 3: Products & Services ────────────────────────────
    (
        "Products & Services",
        [
            "PRODUCTS & SERVICES",
            "",
            "1. CloudSync Pro (Cloud Infrastructure)",
            "   Version: 4.0 (released March 2024)",
            "   Price: $499/month per workspace",
            "   Customers: 2,800 enterprise accounts",
            "   Key Features:",
            "     - Multi-cloud orchestration (AWS, Azure, GCP)",
            "     - 99.99% uptime SLA",
            "     - Zero-trust security with end-to-end encryption",
            "     - Auto-scaling up to 100,000 concurrent users",
            "",
            "2. DataGuard AI (AI-Powered Analytics)",
            "   Version: 2.5 (released August 2024)",
            "   Price: $299/month per seat",
            "   Customers: 1,950 enterprise accounts",
            "   Key Features:",
            "     - Real-time anomaly detection using transformer models",
            "     - Natural language query interface (ask your data)",
            "     - GDPR, HIPAA, and SOC 2 Type II compliant",
            "     - Integration with 150+ data sources",
            "",
            "3. SmartFlow ERP (Enterprise Workflow)",
            "   Version: 1.8 (released November 2024)",
            "   Price: Custom enterprise pricing",
            "   Customers: 620 enterprise accounts",
            "   Key Features:",
            "     - End-to-end supply chain automation",
            "     - AI-driven demand forecasting (92% accuracy)",
            "     - SAP and Salesforce native integration",
            "     - Mobile-first interface",
        ],
    ),
    # ── PAGE 4: People, Markets & Strategy ─────────────────────
    (
        "People, Markets & Strategy",
        [
            "PEOPLE & MARKETS",
            "",
            "Workforce",
            "  Total Employees       :  5,200  (full-time)",
            "  Engineering & Product :  2,340  (45%)",
            "  Sales & Marketing     :  1,040  (20%)",
            "  Customer Success      :    780  (15%)",
            "  G&A & Finance         :    520  (10%)",
            "  Research & AI Lab     :    520  (10%)",
            "",
            "  New hires in 2024     :  1,100",
            "  Attrition rate        :  8.2%  (industry avg: 13.4%)",
            "  Women in leadership   :  47%",
            "",
            "Global Presence",
            "  Headquarters   : San Francisco, CA, USA",
            "  Offices        : 15 countries",
            "  Active Markets : USA, UK, Germany, France, India, Japan,",
            "                   Australia, Canada, Singapore, UAE,",
            "                   Brazil, South Korea, Netherlands,",
            "                   Sweden, Ireland",
            "  Market Cap     : $412,000,000  (as of Dec 31, 2024)",
            "",
            "2025 Strategic Priorities",
            "  1. Launch DataGuard AI v3.0 with generative AI features (Q2 2025)",
            "  2. Expand into LATAM and Southeast Asia (target: +5 countries)",
            "  3. Achieve $110M revenue target (29% growth)",
            "  4. IPO evaluation — investment banks engaged (decision Q3 2025)",
            "  5. Acquire 2 complementary SaaS companies in AI/ML space",
        ],
    ),
]

# ─────────────────────────────────────────────────────────────
# PDF GENERATION
# ─────────────────────────────────────────────────────────────

def create_pdf(output_path: Path = OUTPUT) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open()

    for page_title, lines in PAGES:
        page = doc.new_page(width=595, height=842)  # A4 portrait

        # ── Header bar ─────────────────────────────────────────
        page.draw_rect(fitz.Rect(0, 0, 595, 50), color=(0.1, 0.3, 0.6), fill=(0.1, 0.3, 0.6))
        page.insert_text(
            (20, 33),
            "TechCorp Inc.  |  Annual Report 2024",
            fontsize=13,
            color=(1, 1, 1),
            fontname="helv",
        )

        # ── Page title ─────────────────────────────────────────
        page.insert_text(
            (40, 80),
            page_title,
            fontsize=16,
            color=(0.1, 0.3, 0.6),
            fontname="helv",
        )
        page.draw_line((40, 90), (555, 90), color=(0.1, 0.3, 0.6), width=1.5)

        # ── Body text ──────────────────────────────────────────
        y = 112
        for line in lines:
            fontsize = 10.5
            color    = (0.1, 0.1, 0.1)

            # Section headers (ALL CAPS lines)
            if line.isupper() and line.strip():
                fontsize = 11.5
                color    = (0.1, 0.3, 0.6)
                y += 4

            # Sub-headers (lines ending with a colon that aren't indented)
            elif line.endswith(":") and not line.startswith(" "):
                fontsize = 10.5
                color    = (0.2, 0.2, 0.2)

            if line.strip():
                page.insert_text(
                    (40, y),
                    line,
                    fontsize=fontsize,
                    color=color,
                    fontname="helv",
                )
            y += 16

        # ── Footer ─────────────────────────────────────────────
        page.draw_line((40, 810), (555, 810), color=(0.7, 0.7, 0.7), width=0.5)
        page.insert_text(
            (40, 825),
            "Confidential — TechCorp Inc. 2024 Annual Report",
            fontsize=8,
            color=(0.5, 0.5, 0.5),
            fontname="helv",
        )
        page.insert_text(
            (500, 825),
            f"Page {PAGES.index((page_title, lines)) + 1} of {len(PAGES)}",
            fontsize=8,
            color=(0.5, 0.5, 0.5),
            fontname="helv",
        )

    doc.save(str(output_path))
    doc.close()
    print(f"PDF created: {output_path}  ({output_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    create_pdf()
