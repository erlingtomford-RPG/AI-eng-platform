from openai import OpenAI

class BaseAgent:
    def __init__(self, client: OpenAI, model: str):
        self.client = client
        self.model = model

    def query(self, system: str, user: str, temperature=0.2, max_tokens=2000) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return resp.choices[0].message.content.strip()

class PlannerAgent(BaseAgent):
    def plan(self, task: str, tool_specs: str) -> str:
        system = "You are a planner. You must output ONLY a JSON array of steps."
        user = f"Tools:\n{tool_specs}\n\nTask: {task}\nReturn ONLY the JSON array."
        return self.query(system, user)

class CoderAgent(BaseAgent):
    def generate_code(self, spec: str, language="python") -> str:
        system = (
            f"You are a senior {language} developer. "
            "For Django models, always include a __str__ method that returns the title field. "
            "Write clean, well-documented code. Return ONLY the code, no markdown."
        )
        user = f"Spec: {spec}\nWrite the code with no extra text."
        return self.query(system, user)

class TestingAgent(BaseAgent):
    def generate_test(self, code: str, test_type="pytest") -> str:
        system = (
            "You are a test engineer. Write a Django TestCase for the given model code. "
            "Import the model using 'from .models import Task' (relative import). "
            "The test must create an instance and verify fields. "
            "Return ONLY the test code, no markdown, no explanation."
        )
        user = f"Model code:\n{code}\nWrite the test code."
        return self.query(system, user, temperature=0.1)

class DebuggerAgent(BaseAgent):
    def fix(self, code: str, error: str) -> str:
        system = "You are a debugger. Fix the code to resolve the error. Return ONLY the fixed code, no markdown."
        user = f"Code:\n{code}\nError:\n{error}\nReturn the corrected code."
        return self.query(system, user)

class DocumentationAgent(BaseAgent):
    def generate_docs(self, code: str) -> str:
        system = "You are a technical writer. Write comprehensive documentation for the given code."
        user = f"Code:\n{code}\nWrite the documentation."
        return self.query(system, user)

class MLAgent(BaseAgent):
    def design_pipeline(self, problem: str) -> str:
        system = "You are an ML engineer. Design a PyTorch pipeline for the given problem."
        user = f"Problem: {problem}\nDescribe the model architecture and training steps."
        return self.query(system, user)
