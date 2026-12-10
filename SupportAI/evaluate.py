from engine import SupportAI

CASES = [
    ("sftp connection timeout on receiver", "Connectivity"),
    ("401 unauthorized calling partner", "Connectivity"),
    ("mapping error missing field in idoc", "Mapping"),
    ("messages stuck in the queue", "Monitoring"),
    ("wrong file name on outbound file", "Configuration"),
    ("cannot log in to monitoring", "Access"),
    ("coffee machine is broken", "Unknown"),
]
bot = SupportAI()
correct = 0
for text, expected in CASES:
    got = bot.triage(text)["category"]
    correct += got == expected
    print(f"{'PASS' if got == expected else 'FAIL'}  {text!r} -> {got}")
print(f"Accuracy: {correct}/{len(CASES)}")
