import requests
import json

class Agent:
    def __init__(self, name, role):
        self.name = name
        self.role = role
        self.model = "llama3.2"
        self.url = "http://host.docker.internal:11434/api/chat"

    def think(self, task):
        print(f"\n Our dear *{self.name}* bot is working... hang tight! not with rope in your neck ;P")

        messages = [
            {"role": "system", "content": self.role},
            {"role": "user", "content": task}
        ]

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False
                }
            )
            result = response.json()
            return result["message"]["content"]
        
        except Exception as e:
            print(f"ooooooooooooooooooooooopssssssssssssssssssss :( \n {self.name} failed: {e}")
            return None