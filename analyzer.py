import re

CAT={"D":"Delivery","Q":"Product Quality","W":"Wrong Product","R":"Refund","P":"Payment","O":"Other"}
SEN={"Neg":"Negative","Neu":"Neutral","Pos":"Positive"}
PRI={"H":"High","M":"Medium","L":"Low"}
SOLUTIONS={
 "Delivery":"Track the order and update the customer.",
 "Product Quality":"Request product evidence and arrange a replacement or return.",
 "Wrong Product":"Verify the order and arrange delivery of the correct product.",
 "Refund":"Check refund status and process the eligible refund.",
 "Payment":"Verify the transaction and investigate the payment issue.",
 "Other":"Forward the complaint to customer support."}


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return re.sub(r"\s+", " ", text).strip()


RULES = [   # checked from top to bottom
 ("Refund",          r"refund|money back|return(ed)?|cancel my order"),
 ("Wrong Product",   r"wrong|incorrect|different|ordered .*(received|got)"),
 ("Payment",         r"payment|transaction|charged|deducted|debited|billing"),
 ("Product Quality", r"damaged|broken|scratch(es|ed)?|defective|not working|poor quality"),
 ("Delivery",        r"deliver(y|ed)?|arrived?|delayed|late|parcel|missing|courier|shipment"),
]

def classify_complaint(text):
    text = clean_text(text)
    for category, pattern in RULES:
        if re.search(rf"\b({pattern})\b", text):
            return category
    return "Other"

POSITIVE = r"happy|excellent|good|thank|thanks|great|satisfied|love"
NEGATIVE = (r"bad|damaged|broken|terrible|poor|angry|failed|missing|wrong|incorrect|different|"
            r"delayed|late|defective|scratches|twice|extra|unsuccessful|error|less|never|"
            r"not (working|arrived|reachable|been processed|get|deliver|happy|good|satisfied)|"
            r"did not|money back|cancel|ordered .*(received|got)")

def analyze_sentiment(text):
    text = clean_text(text)
    positive = re.search(rf"(?<!not )\b({POSITIVE})\b", text)
    negative = re.search(rf"\b({NEGATIVE})\b", text)
    if positive and negative: return "Mixed"
    if positive: return "Positive"
    if negative: return "Negative"
    return "Neutral"

HIGH = r"twice|empty package|not delivered|never got|money (was )?deducted|fraud|seriously damaged"

def detect_priority(category, text):
    text = clean_text(text)
    if category == "Payment" or re.search(rf"\b({HIGH})\b", text):
        return "High"
    if category == "Other":
        return "Low"
    return "Medium"

def suggest_solution(category):
    return SOLUTIONS.get(category, SOLUTIONS["Other"])

def analyze(complaint):
    sentiment = analyze_sentiment(complaint)
    # praise is not a complaint, so it is not routed to a problem team
    category = "Other" if sentiment == "Positive" else classify_complaint(complaint)
    return {"Complaint": complaint, "Category": category, "Sentiment": sentiment,
            "Priority": detect_priority(category, complaint),
            "Solution": "No action needed. Thank the customer." if sentiment == "Positive"
                        else suggest_solution(category)}


