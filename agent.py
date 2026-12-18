
import json
import math
import re
import requests


# ==========================================
# 1. OLLAMA CONFIGURATION
# ==========================================

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"

MAX_TOOL_ROUNDS = 5
MAX_TOOL_CALLS = 10
REQUEST_TIMEOUT = 120


# ==========================================
# 2. INPUT VALIDATION
# ==========================================

def validate_number(value, field_name):
    """Validate a finite integer or float."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a number.")

    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number.")

    return value


# ==========================================
# 3. PYTHON TOOL FUNCTIONS
# ==========================================

# Tool 1: GST Calculator

def calculate_gst(amount, percentage):

    amount = validate_number(amount, "Amount")
    percentage = validate_number(percentage, "Percentage")

    if amount < 0:
        raise ValueError("Amount cannot be negative.")

    if not 0 <= percentage <= 100:
        raise ValueError("GST percentage must be between 0 and 100.")

    gst_amount = amount * percentage / 100

    return {
        "original_amount": amount,
        "gst_percentage": percentage,
        "gst_amount": round(gst_amount, 2),
        "total_amount": round(amount + gst_amount, 2)
    }


# Tool 2: Addition

def add_numbers(num1, num2):

    num1 = validate_number(num1, "First number")
    num2 = validate_number(num2, "Second number")

    result = num1 + num2

    if not math.isfinite(result):
        raise ValueError("The result is outside the supported range.")

    return {
        "num1": num1,
        "num2": num2,
        "result": result
    }


# Tool 3: Discount Calculator

def calculate_discount(price, percentage):

    price = validate_number(price, "Price")
    percentage = validate_number(percentage, "Percentage")

    if price < 0:
        raise ValueError("Price cannot be negative.")

    if not 0 <= percentage <= 100:
        raise ValueError("Discount percentage must be between 0 and 100.")

    discount = price * percentage / 100

    return {
        "original_price": price,
        "discount_percentage": percentage,
        "discount_amount": round(discount, 2),
        "final_price": round(price - discount, 2)
    }


# Tool 4: Text Analyzer

def analyze_text(text):

    if not isinstance(text, str):
        raise ValueError("Input must be text.")

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    words = text.split()

    sentences = [
        sentence
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    return {
        "word_count": len(words),
        "character_count": len(text),
        "characters_without_spaces": len("".join(text.split())),
        "sentence_count": len(sentences),
        "line_count": len(text.splitlines())
    }


# Tool 5: Action Item Extractor


def extract_action_items(text):

    if not isinstance(text, str):
        raise ValueError("Input must be text.")

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    # Split input into individual sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    action_items = []

    action_pattern = re.compile(
        r'\b(complete|finish|test|submit|prepare|review|'
        r'create|build|develop|fix|update|deploy|check|'
        r'implement|write|send|verify|document)\b',
        re.IGNORECASE
    )

    deadline_pattern = re.compile(
        r'\b(?:by|on|before|until|due(?:\s+on)?)\s+'
        r'(Monday|Tuesday|Wednesday|Thursday|Friday|'
        r'Saturday|Sunday|tomorrow|today|next week)\b',
        re.IGNORECASE
    )

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        # Find an action verb
        action_match = action_pattern.search(sentence)

        if not action_match:
            continue

        # Find the stated deadline
        deadline_match = deadline_pattern.search(sentence)

        deadline = None

        if deadline_match:
            deadline = deadline_match.group(1)

        # Remove introductory phrases
        task = sentence[action_match.start():]

        # Remove deadline from task description
        task = deadline_pattern.sub("", task)

        # Clean punctuation and whitespace
        task = task.strip(" .,;:")

        if task:
            action_items.append({
                "task": task,
                "deadline": deadline
            })

    return {
        "action_items": action_items,
        "total_tasks": len(action_items)
    }



# ==========================================
# 4. TOOL DEFINITIONS FOR OLLAMA
# ==========================================

tools = [

    {
        "type": "function",
        "function": {
            "name": "calculate_gst",
            "description": (
                "Calculate GST on an amount and return "
                "the GST amount and total including GST."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "percentage": {"type": "number"}
                },
                "required": ["amount", "percentage"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "add_numbers",
            "description": "Add two numbers and return their sum.",
            "parameters": {
                "type": "object",
                "properties": {
                    "num1": {"type": "number"},
                    "num2": {"type": "number"}
                },
                "required": ["num1", "num2"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": (
                "Calculate a discount on a price and return "
                "the discount amount and final price."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "price": {"type": "number"},
                    "percentage": {"type": "number"}
                },
                "required": ["price", "percentage"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "analyze_text",
            "description": (
                "Use ONLY when the user asks for text statistics "
                "such as word count, character count, sentence count, "
                "or line count."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The exact text whose statistics are requested."
                    }
                },
                "required": ["text"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "extract_action_items",
            "description": (
                "Use when the user explicitly asks to extract, identify, "
                "list, or structure action items, tasks, to-dos, or deadlines "
                "from text. Do NOT use for word counts or general text statistics."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": (
                            "The text from which action items and "
                            "stated deadlines must be extracted."
                        )
                    }
                },
                "required": ["text"],
                "additionalProperties": False
            }
        }
    }

]


# ==========================================
# 5. TOOL ROUTING AND EXECUTION
# ==========================================

AVAILABLE_FUNCTIONS = {
    "calculate_gst": calculate_gst,
    "add_numbers": add_numbers,
    "calculate_discount": calculate_discount,
    "analyze_text": analyze_text,
    "extract_action_items": extract_action_items
}


# Detect explicit action-item extraction requests

ACTION_REQUEST_PATTERN = re.compile(
    r"\b(extract|identify|find|list|show|organize|structure)\b"
    r".{0,60}\b(action items?|tasks?|to[- ]dos?|deadlines?|pending work)\b"
    r"|\b(action items?|tasks?|to[- ]dos?)\b"
    r".{0,60}\b(extract|identify|find|list|show|organize|structure)\b",
    re.IGNORECASE | re.DOTALL
)


# Detect text-analysis requests

TEXT_STATS_PATTERN = re.compile(
    r"\b(word count|character count|characters without spaces|"
    r"sentence count|line count|text statistics|analy[sz]e this text)\b",
    re.IGNORECASE
)


def select_tools_for_request(user_message):
    """
    Restrict available tools based on the user's explicit request.
    """

    if ACTION_REQUEST_PATTERN.search(user_message):

        return [
            tool for tool in tools
            if tool["function"]["name"] == "extract_action_items"
        ]

    if TEXT_STATS_PATTERN.search(user_message):

        return [
            tool for tool in tools
            if tool["function"]["name"] == "analyze_text"
        ]

    return tools


def execute_tool(name, arguments):

    if name not in AVAILABLE_FUNCTIONS:
        raise ValueError(f"Unknown tool requested: {name}")

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")

    return AVAILABLE_FUNCTIONS[name](**arguments)


# ==========================================
# 6. OLLAMA REQUEST HELPER
# ==========================================

def call_ollama(
    messages,
    enable_tools=True,
    json_mode=False,
    available_tools=None
):

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }

    if enable_tools:

        payload["tools"] = (
            available_tools
            if available_tools is not None
            else tools
        )

    if json_mode:
        payload["format"] = "json"

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    result = response.json()

    if "message" not in result:
        raise RuntimeError("Ollama returned an invalid response.")

    return result["message"]


# ==========================================
# 7. MAIN AI AGENT
# ==========================================

def run_agent(user_message, conversation_history=None):

    if not isinstance(user_message, str) or not user_message.strip():
        raise ValueError("User message cannot be empty.")

    if conversation_history is None:
        conversation_history = []

    # Select only relevant tools for this request

    selected_tools = select_tools_for_request(user_message)

    selected_tool_names = [
        item["function"]["name"]
        for item in selected_tools
    ]

    print(
        f"[AI AGENT] Available tools for this request: "
        f"{selected_tool_names}"
    )

    # System instructions

    system_message = {
        "role": "system",
        "content": (
            "You are a reliable AI Workflow Assistant powered by Ollama.\n"

            "Follow these rules:\n"

            "1. Answer the user's latest request directly.\n"

            "2. Use previous conversation history only when relevant.\n"

            "3. Never invent facts, calculations, deadlines, or tool results.\n"

            "4. Use the appropriate available tool when the request requires it.\n"

            "5. Do not call unrelated tools. Use only the tool that matches the request.\n"

            "6. For action-item extraction, call extract_action_items and present "
            "every returned task with its deadline. If deadline is null, say "
            "'Not specified'. Do not call analyze_text for this request.\n"

            "7. For text statistics, call analyze_text. Do not call "
            "extract_action_items for this request.\n"

            "8. For calculations, use the relevant calculator tool.\n"

            "9. You may call multiple tools only when the user genuinely asks "
            "for multiple different operations.\n"

            "10. Never claim that a tool was executed unless it was actually executed.\n"

            "11. If a tool returns an error, explain it clearly.\n"

            "12. Keep the final answer clear and concise.\n"
        )
    }

    messages = [
        system_message,
        *conversation_history,
        {
            "role": "user",
            "content": user_message
        }
    ]

    total_tool_calls = 0

    # ======================================
    # 8. CONTROLLED TOOL EXECUTION LOOP
    # ======================================

    for round_number in range(MAX_TOOL_ROUNDS):

        print(
            f"\n[AI AGENT] Tool round: {round_number + 1}"
        )

        assistant_message = call_ollama(
            messages,
            enable_tools=True,
            available_tools=selected_tools
        )

        tool_calls = assistant_message.get("tool_calls", [])

        # No tool requested

        if not tool_calls:

            messages.append(assistant_message)

            print("[AI AGENT] No more tools required.")

            return (
                assistant_message.get("content", ""),
                messages[1:]
            )

        # Preserve assistant tool-call message

        messages.append(assistant_message)

        # ==================================
        # 9. EXECUTE REQUESTED TOOLS
        # ==================================

        for tool_call in tool_calls:

            tool_name = "unknown"

            total_tool_calls += 1

            try:

                function_data = tool_call["function"]

                tool_name = function_data["name"]

                arguments = function_data["arguments"]

                # Convert JSON string arguments if necessary

                if isinstance(arguments, str):
                    arguments = json.loads(arguments)

                print(
                    f"[AI AGENT] Tool requested: {tool_name}"
                )

                print(
                    f"[AI AGENT] Arguments: {arguments}"
                )

                # Enforce maximum execution limit

                if total_tool_calls > MAX_TOOL_CALLS:

                    raise ValueError(
                        "Maximum tool execution limit reached."
                    )

                # Enforce request-specific tool allowlist

                if tool_name not in selected_tool_names:

                    raise ValueError(
                        f"Tool '{tool_name}' is not allowed for this request."
                    )

                # Execute approved Python function

                tool_result = execute_tool(
                    tool_name,
                    arguments
                )

            except (
                ValueError,
                TypeError,
                KeyError,
                json.JSONDecodeError
            ) as error:

                tool_result = {
                    "error": str(error)
                }

            except Exception as error:

                tool_result = {
                    "error": f"Tool execution failed: {str(error)}"
                }

            # Log tool result

            print(
                f"[AI AGENT] Tool result: {tool_result}"
            )

            # Send result back to Ollama

            messages.append({
                "role": "tool",
                "tool_name": tool_name,
                "content": json.dumps(tool_result)
            })

    # ======================================
    # 10. FINAL RESPONSE
    # ======================================

    print(
        "\n[AI AGENT] Tool execution limit reached."
    )

    final_message = call_ollama(
        messages,
        enable_tools=False
    )

    messages.append(final_message)

    final_answer = final_message.get(
        "content",
        "I could not complete the requested workflow."
    )

    return (
        final_answer,
        messages[1:]
    )
