import os
import requests
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def search_company(company_name):
    """Search for company info using a web search"""
    print(f"\n🔍 Searching for: {company_name}")
    
    api_key = os.getenv("SERPER_API_KEY")
    
    if not api_key:
        print("   ℹ️  No search API key — using Claude's built-in knowledge")
        return None
    
    headers = {
        'X-API-KEY': api_key,
        'Content-Type': 'application/json'
    }
    
    payload = {
        "q": f"{company_name} company overview recent news 2026",
        "num": 5
    }
    
    response = requests.post(
        'https://google.serper.dev/search',
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        results = response.json()
        snippets = []
        for result in results.get('organic', [])[:5]:
            snippets.append(f"- {result.get('title', '')}: {result.get('snippet', '')}")
        return '\n'.join(snippets)
    
    return None

def generate_discovery_brief(company_name, search_results=None):
    print(f"\n🤖 Generating discovery brief for: {company_name}")
    
    context = ""
    if search_results:
        context = f"""
Here is recent information found about the company:
{search_results}

Use this information to enrich your brief.
"""
    
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1500,
        messages=[
            {
                "role": "user",
                "content": f"""You are an expert enterprise sales consultant preparing a discovery call brief.

Generate a comprehensive pre-call discovery brief for a sales engineer about to have a first call with {company_name}.
{context}

Your brief must include:

1. COMPANY OVERVIEW
   - What they do, industry, size, and market position

2. LIKELY PAIN POINTS
   - Top 3-5 business challenges this type of company typically faces
   - Specific operational or technical pain points

3. STRATEGIC PRIORITIES
   - What they are likely focused on right now (growth, efficiency, compliance, etc.)

4. DISCOVERY QUESTIONS
   - 5 powerful open-ended questions to ask on the call
   - Mix of business, technical, and strategic questions

5. SUCCESS METRICS
   - KPIs they likely care about (revenue, efficiency, cost reduction, etc.)

6. COMPETITIVE LANDSCAPE
   - Key competitors they may be evaluating
   - How to position against them

7. CONVERSATION STARTERS
   - 2-3 ice-breaker topics relevant to their business

Format as a clean, professional pre-call brief a sales engineer would use."""
            }
        ]
    )
    
    return message.content[0].text

def save_brief(company_name, brief):
    filename = f"{company_name.replace(' ', '_').lower()}_discovery_brief.txt"
    with open(filename, 'w') as f:
        f.write(f"SALES DISCOVERY BRIEF\n")
        f.write(f"Company: {company_name}\n")
        f.write("=" * 50 + "\n\n")
        f.write(brief)
    print(f"✅ Brief saved: {filename}")
    return filename

def run(company_name):
    print("\n🚀 Sales Discovery Assistant")
    print("=" * 45)
    print(f"   Target company: {company_name}")
    
    # Search for company info
    search_results = search_company(company_name)
    
    # Generate brief
    brief = generate_discovery_brief(company_name, search_results)
    
    # Print brief
    print("\n" + "=" * 45)
    print(brief)
    print("=" * 45)
    
    # Save brief
    save_brief(company_name, brief)
    
    print("\n🎉 Done!")

if __name__ == "__main__":
    company_name = input("\n🏢 Enter company name: ")
    run(company_name)