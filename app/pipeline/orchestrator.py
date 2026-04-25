import autogen
import json
from app.agents.bug_finder import create_bug_finder
from app.agents.root_cause import create_root_cause_analyzer
from app.agents.fix_generator import create_fix_generator
from app.agents.code_reviewer import create_code_reviewer
from app.models.schemas import DebugResponse, BugDetail
from app.config import llm_config

def run_debug_pipeline(code: str, language: str) -> DebugResponse:

    # Create all agents
    bug_finder = create_bug_finder()
    root_cause_analyzer = create_root_cause_analyzer()
    fix_generator = create_fix_generator()
    code_reviewer = create_code_reviewer()

    # User proxy — starts the conversation, no human input
    user_proxy = autogen.UserProxyAgent(
        name="UserProxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=0,
        code_execution_config=False
    )

    # Round robin group chat — fixed order, one turn each
    group_chat = autogen.GroupChat(
        agents=[user_proxy, bug_finder, root_cause_analyzer, fix_generator, code_reviewer],
        messages=[],
        max_round=5,
        speaker_selection_method="round_robin"
    )

    manager = autogen.GroupChatManager(
        groupchat=group_chat,
        llm_config=llm_config
    )

    # Kick off the pipeline with the initial message
    user_proxy.initiate_chat(
        manager,
        message=f"""
        You are an AI debugging team. Analyze and fix the following 
        {language} code.

        Each agent must do their job in order:
        1. BugFinder — find all bugs and return JSON
        2. RootCauseAnalyzer — explain why each bug exists and return JSON
        3. FixGenerator — fix all bugs and return the complete fixed code as JSON
        4. CodeReviewer — review the fix and return approval status as JSON

        Code to debug:
        {code}
        """
    )

    def extract_json(content: str) -> dict:
        try:
            content = content.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            return json.loads(content)
        except Exception:
            return {}

    # Extract each agent's response from the chat history
    messages = group_chat.messages
    bug_data = {}
    rca_data = {}
    fix_data = {}
    review_data = {}

    for msg in messages:
        name = msg.get("name", "")
        content = msg.get("content", "")
        parsed = extract_json(content)

        if name == "BugFinder":
            bug_data = parsed
        elif name == "RootCauseAnalyzer":
            rca_data = parsed
        elif name == "FixGenerator":
            fix_data = parsed
        elif name == "CodeReviewer":
            review_data = parsed

    # Build and return final response
    return DebugResponse(
        language=language,
        bugs_found=[
            BugDetail(
                line=bug.get("line", 0),
                description=bug.get("description", ""),
                severity=bug.get("severity", "error")
            )
            for bug in bug_data.get("bugs", [])
        ],
        root_causes=[
            rc.get("cause", "") for rc in rca_data.get("root_causes", [])
        ],
        fixed_code=fix_data.get("fixed_code", ""),
        review_status=review_data.get("review_status", "rejected"),
        review_comments=review_data.get("comments", "")
    )