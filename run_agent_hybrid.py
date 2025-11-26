import click
import json
import dspy
import os
from rich.console import Console
from rich.progress import track

# Import our graph builder
from agent.graph_hybrid import build_graph

# Initialize Rich console for pretty output
console = Console()


def setup_dspy():
    """
    Connects to the local Ollama instance using DSPy 3.0 syntax.
    """
    # UPDATED: Use dspy.LM with the 'ollama_chat/' prefix
    lm = dspy.LM(
        model='ollama_chat/phi3.5:3.8b-mini-instruct-q4_K_M',
        api_base='http://localhost:11434',  # Standard Ollama port
        api_key='',  # Not needed for local
        temperature=0.0
    )
    dspy.configure(lm=lm)
    return lm


@click.command()
@click.option('--batch', help='Path to input JSONL file', required=True)
@click.option('--out', help='Path to output JSONL file', required=True)
def main(batch, out):
    """
    Main execution loop for the Retail Analytics Copilot.
    """
    # 1. Setup Model
    try:
        setup_dspy()
        console.print("[green]✓ Connected to Ollama (Phi-3.5)[/green]")
    except Exception as e:
        console.print(f"[red]Failed to connect to Ollama: {e}[/red]")
        console.print("Did you run 'ollama serve' (or open the app)?")
        return

    # 2. Build the Graph
    app = build_graph()

    # 3. Process Questions
    # Read inputs
    with open(batch, 'r', encoding='utf-8') as f:
        questions = [json.loads(line) for line in f if line.strip()]

    console.print(f"Processing {len(questions)} questions...")

    # Open output file
    with open(out, 'w', encoding='utf-8') as f_out:
        for q_data in track(questions, description="Running Agent..."):

            # Prepare state input
            initial_state = {
                "question": q_data['question'],
                "format_hint": q_data['format_hint'],
                "repair_attempts": 0,
                "error": None
            }

            # Run the Graph
            try:
                final_state = app.invoke(initial_state)
            except Exception as e:
                console.print(f"[red]Error processing question {q_data['id']}: {e}[/red]")
                continue

            # Format Output according to Contract
            output_entry = {
                "id": q_data['id'],
                "final_answer": final_state.get("final_answer"),
                "sql": final_state.get("sql_query", ""),
                "confidence": 1.0 if not final_state.get("error") else 0.5,
                "explanation": final_state.get("explanation", "Processed by Hybrid Agent."),
                "citations": final_state.get("citations", [])
            }

            # Write to file immediately
            f_out.write(json.dumps(output_entry) + "\n")
            f_out.flush()

    console.print(f"[bold green]Done! Results saved to {out}[/bold green]")


if __name__ == '__main__':
    main()