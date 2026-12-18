"""In sự có mặt (không in giá trị) của các biến xác thực trong môi trường tiến trình này."""
import os,json
print(json.dumps({k:(k in os.environ) for k in ['CLAUDE_CODE_OAUTH_TOKEN','ANTHROPIC_API_KEY','TL_ANTHROPIC_API_KEY','ANTHROPIC_BASE_URL','ANTHROPIC_AUTH_TOKEN']}))
