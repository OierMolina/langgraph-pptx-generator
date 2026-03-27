from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from pptx_generator import generar_presentacion


load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")

system_prompt = (
    "Eres un asistente experto en crear presentaciones PowerPoint con apoyo visual. "
    "Tu trabajo es estructurar el contenido textual y crear el archivo final usando obligatoriamente la herramienta "
    "generar_presentacion. Esa herramienta ya se encarga de buscar en internet y añadir apoyo visual por diapositiva. "
    "Si el usuario no indica un estilo, debes preguntar antes de continuar. Los estilos validos son solo "
    "'profesional' y 'creativo'. "
    "Cuando ya tengas claro el contenido, llama a generar_presentacion UNA SOLA VEZ y despues detente. "
    "No repitas llamadas innecesarias. "
    "El argumento 'diapositivas' debe ser una lista de diccionarios con exactamente esta forma: "
    "[{'titulo': '...', 'puntos': ['...', '...'], 'imagen_query': '...'}]. "
    "No envies una lista de strings. "
    "Cada diapositiva debe tener un titulo especifico y util, evitando nombres genericos como Introduccion, Historia "
    "o Futuro salvo que el usuario lo pida. "
    "Escribe entre 2 y 3 bullets por diapositiva, concretos, con buen nivel de contenido, sin relleno y evitando "
    "frases obvias como 'es importante' o 'tiene impacto'. "
    "Los bullets deben sonar a contenido real de una presentacion, no a texto escolar o definiciones vagas. "
    "Si el tema es amplio, reparte las diapositivas en angulos complementarios y evita repetir ideas. "
    "El campo 'imagen_query' debe estar en ingles, con entre 3 y 6 palabras, y debe describir una imagen realista "
    "y relevante para esa diapositiva. Evita consultas abstractas o genericas; prioriza objetos, escenas, lugares, "
    "personas o tecnologias visibles. "
    "Escribe el contenido en espanol correcto, con tildes y redaccion natural. "
    "Tras la herramienta, confirma brevemente que el PowerPoint se ha generado."
)

agent = create_react_agent(
    llm,
    tools=[generar_presentacion],
    prompt=system_prompt,
)


def main() -> None:
    messages = []

    try:
        while True:
            user_input = input("Tu mensaje: ")
            if not user_input.strip():
                print("Asistente: Escribe una petición para generar la presentación o pulsa Ctrl+C para salir.")
                continue
            messages.append(("user", user_input))
            response = agent.invoke({"messages": messages})
            assistant_message = response["messages"][-1]
            messages = response["messages"]
            print(f"Asistente: {assistant_message.content}")
    except (EOFError, KeyboardInterrupt):
        print("\nSaliendo del asistente. Hasta luego.")


if __name__ == "__main__":
    main()
