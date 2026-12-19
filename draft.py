def loan_check(salary, score):
    if salary > 30000 and score >= 700:
        return "APPROVED"
    else:
        return "REJECTED"
