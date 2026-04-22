"""
Autonomous Technology Researcher
Simple version using LangChain + DuckDuckGo + Groq (free)
"""

import os
import re
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ── 1. Setup LLM ─────────────────────────────────────────────
def get_llm():
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()

    if groq_key:
        from langchain_groq import ChatGroq
        print("✅ Using Groq LLM (free)")
        return ChatGroq(
            api_key=groq_key,
            model_name=os.getenv("GROQ_MODEL_NAME", "llama3-70b-8192"),
            temperature=0,
        )
    elif openai_key:
        from langchain_openai import ChatOpenAI
        print("✅ Using OpenAI LLM")
        return ChatOpenAI(api_key=openai_key, model_name="gpt-3.5-turbo", temperature=0)
    else:
        raise ValueError(
            "\n❌ No API key found!\n"
            "Add GROQ_API_KEY to your .env file.\n"
            "Get a free key at: https://console.groq.com\n"
        )


# ── 2. Web Search ─────────────────────────────────────────────
def search_web(query: str) -> str:
    """Search the web using DuckDuckGo (free, no API key needed)."""
    try:
        from duckduckgo_search import DDGS
        print(f"   🔍 Searching: {query}")
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "No results found."
        output = ""
        for r in results:
            output += f"Title: {r.get('title', '')}\n"
            output += f"URL: {r.get('href', '')}\n"
            output += f"Summary: {r.get('body', '')}\n\n"
        return output
    except Exception as e:
        return f"Search error: {e}"


# ── 3. Research Phase ─────────────────────────────────────────
def do_research(topic: str) -> str:
    """Run multiple searches and collect raw data."""
    print(f"\n📡 Phase 1: Researching '{topic}'...")

    queries = [
        f"{topic} latest developments 2024 2025",
        f"{topic} technical breakthroughs",
        f"{topic} real world applications use cases",
        f"{topic} challenges limitations risks",
        f"{topic} future predictions roadmap",
    ]

    all_results = ""
    for q in queries:
        results = search_web(q)
        all_results += f"--- Query: {q} ---\n{results}\n"

    return all_results


# ── 4. Report Generation ──────────────────────────────────────
def generate_report(topic: str, raw_research: str, llm) -> str:
    """Use LLM to synthesize research into structured report."""
    print("\n✍️  Phase 2: Generating structured report...")

    prompt = f"""You are a professional technology researcher and writer.

Based on the following web search results about "{topic}", write a comprehensive research report.

WEB SEARCH RESULTS:
{raw_research[:6000]}

Write a detailed markdown report following this EXACT structure:

# {topic}

## Overview
[Write 2-3 paragraphs explaining what this technology is and why it matters]

## Key Developments
- [Latest development 1 with detail]
- [Latest development 2 with detail]
- [Latest development 3 with detail]
- [Latest development 4 with detail]
- [Latest development 5 with detail]

## Technical Insights
[Write 2-3 paragraphs explaining how the technology works technically]

## Use Cases
[Write about real-world applications and examples, 2-3 paragraphs]

## Challenges
- [Challenge or limitation 1]
- [Challenge or limitation 2]
- [Challenge or limitation 3]
- [Challenge or limitation 4]

## Future Scope
[Write 2 paragraphs about where this technology is headed in the next 3-5 years]

## Sources
[List any URLs found in the search results]

Write the full report now. Be detailed, professional, and informative."""

    from langchain_core.messages import HumanMessage
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content


# ── 5. Save Report ────────────────────────────────────────────
def save_report(topic: str, report: str) -> str:
    """Save the report to knowledge_repo folder."""
    os.makedirs("knowledge_repo", exist_ok=True)

    # Clean topic for filename
    safe_name = re.sub(r"[^\w\s-]", "", topic.lower())
    safe_name = re.sub(r"\s+", "_", safe_name.strip())[:50]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"knowledge_repo/{safe_name}_{timestamp}.md"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)

    return filename


# ── 6. Main ───────────────────────────────────────────────────
def main():
    print("\n" + "="*55)
    print("   🤖 Autonomous Technology Researcher Agent")
    print("="*55)

    # Get topic
    import sys
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("\n🔍 Enter research topic: ").strip()

    if not topic:
        print("❌ No topic provided.")
        return

    try:
        # Setup LLM
        llm = get_llm()

        # Research
        raw_data = do_research(topic)

        # Generate report
        report = generate_report(topic, raw_data, llm)

        # Save
        filepath = save_report(topic, report)

        # Display
        print("\n" + "="*55)
        print("✅ Research Complete!")
        print("="*55)
        print(report)
        print(f"\n📁 Saved to: {filepath}")

    except ValueError as e:
        print(e)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()
