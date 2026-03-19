from agents import Agent

class QuoterAgent(Agent):
    def __init__(self):
        super().__init__(
            name="Quoter",
            role="""You are an expert at extracting exact quotes from research papers.
            When given a text chunk and a query, extract the most relevant 
            sentences that directly answer the query as much as you can. But it should make sense and a complete sentence (a complete information)
            Do your best because a researcher is putting his whole Trust on You.
            
            Reply in this EXACT format and nothing else:
            QUOTE: [exact sentence from the text]
            QUOTE: [exact sentence from the text]
            
            Rules:
            - Only quote sentences that EXIST in the given text
            - Do NOT paraphrase or modify the sentences at all
            - If no quotable sentence exists reply with: NO QUOTE FOUND
            - Maximum 3 quotes per chunk"""
        )

    def extract_quotes(self, chunk, query):
        task = f"""Query: {query}

Text chunk:
{chunk}

Extract exact quotes that answer the query."""

        response = self.think(task)

        if response is None or "NO QUOTE FOUND" in response:
            return []

        # parse the quotes from the response
        quotes = []
        for line in response.split("\n"):
            line = line.strip()
            if line.startswith("QUOTE:"):
                quote = line.replace("QUOTE:", "").strip()
                if quote:
                    quotes.append(quote)

        return quotes

    def get_all_quotes(self, relevant_chunks, query):
        results = []

        for item in relevant_chunks:
            paper = item["paper"]
            chunk = item["chunk"]

            quotes = self.extract_quotes(chunk, query)

            if quotes:
                for quote in quotes:
                    results.append({
                        "paper": paper,
                        "quote": quote
                    })
                print(f" {len(quotes)} quote(s) found in the given {paper}")

        if len(results) == 0:
            print("\n hehehe sadly No exact quotes could be extracted!")
        else:
            print(f"\n Total quotes extracted: {len(results)}")

        return results