from agents import Agent

class CheckerAgent(Agent):
    def __init__(self):
        super().__init__(
            name="Checker",
            role="""You are a relevance checker for research papers.
            When given a text chunk and a query, you must decide
            if the chunk contains information relevant to the query.
            relevant means any kind of information related .. if even just a single connection to it.
            Reply with ONLY one of these two words:
            RELEVANT
            NOT RELEVANT"""
        )

    def check_chunk(self, chunk, query):
        task = f"""Query: {query}
        
Text chunk:
{chunk}

Is this chunk relevant to the query?"""
        
        response = self.think(task)
        
        if response is None:
            return False
        
        return "RELEVANT" in response.upper()

    def find_relevant_chunks(self, all_papers, query, max_retries=3):
        relevant = []

        for paper_name, chunks in all_papers.items():
            print(f"\n Checking: {paper_name} if it's relevant or not :) ")
            paper_relevant = []
            
            for i, chunk in enumerate(chunks):
                print(f"   checking chunk {i+1}/{len(chunks)}...", end="\r")
                
                retries = 0
                is_relevant = False

                # retry logic — try up to max_retries times
                while retries < max_retries:
                    is_relevant = self.check_chunk(chunk, query)
                    
                    if is_relevant:
                        break
                    else:
                        retries += 1

                if is_relevant:
                    paper_relevant.append({
                        "paper": paper_name,
                        "chunk": chunk
                    })

            print(f"  {len(paper_relevant)} relevant chunks found!")
            relevant.extend(paper_relevant)

        if len(relevant) == 0:
            print("\n Ohh Nooo... No relevant chunks found in any paper!")
        else:
            print(f"\n This paper has some relevant info on the topic ;O In couple of minutes you will get what you want :D ")

        return relevant
