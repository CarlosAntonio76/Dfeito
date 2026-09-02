from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain import hub
from langchain.tools import Tool
import os

# 1. Carregar chave API
load_dotenv()

# 2. Definir o Modelo LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0) # 1.1.3

# 3. Definir Ferramentas (Tools)
# Neste exemplo simples, criamos uma função, mas pode ser busca Google, banco de dados, etc.
def calculadora_simples(input_str):
    return eval(input_str) # Apenas para fins didáticos!

tools = [
    Tool(
        name="Calculadora",
        func=calculadora_simples,
        description="Útil para quando você precisa responder perguntas sobre matemática"
    )
]

# 4. Obter um Prompt de Agent da "Central" (LangChain Hub)
prompt = hub.pull("hwchase17/openai-tools-agent")

# 5. Construir o Agente
agent = create_openai_tools_agent(llm, tools, prompt)

# 6. Criar o Executor
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 7. Executar
response = agent_executor.invoke({"input": "Quanto é 1545 multiplicado por 32?"})
print(response["output"])
