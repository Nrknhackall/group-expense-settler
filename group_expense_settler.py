"""Equal-split group expense accounting and repayment suggestions."""
from __future__ import annotations
from decimal import Decimal, InvalidOperation

def cents(value, label):
    try: amount=Decimal(str(value))
    except (InvalidOperation,ValueError) as exc: raise ValueError(f"{label} must be a decimal amount") from exc
    if not amount.is_finite() or amount<0: raise ValueError(f"{label} must be finite and non-negative")
    scaled=amount*100
    if scaled != scaled.to_integral_value(): raise ValueError(f"{label} must have no more than two decimal places")
    return int(scaled)

def settle(participants: list[str], expenses: list[dict]) -> dict:
    if not isinstance(participants,list): raise ValueError("participants must be a list")
    if not participants or any(not isinstance(p,str) or not p.strip() for p in participants): raise ValueError("participants must be non-empty names")
    if len({p.casefold() for p in participants})!=len(participants): raise ValueError("participant names must be unique")
    if not isinstance(expenses,list): raise ValueError("expenses must be a list")
    paid={p:0 for p in participants}; total=0
    for index,expense in enumerate(expenses,start=1):
        if not isinstance(expense,dict): raise ValueError(f"expense {index} must be an object")
        payer=expense.get("paid_by")
        if payer not in paid: raise ValueError(f"unknown payer: {payer}")
        amount=cents(expense.get("amount"),"expense amount")
        paid[payer]+=amount; total+=amount
    share,remainder=divmod(total,len(participants))
    shares={p:share+(1 if i<remainder else 0) for i,p in enumerate(participants)}
    balances={p:paid[p]-shares[p] for p in participants}
    debtors=[[p,-v] for p,v in balances.items() if v<0]
    creditors=[[p,v] for p,v in balances.items() if v>0]
    transfers=[]; i=j=0
    while i<len(debtors) and j<len(creditors):
        amount=min(debtors[i][1],creditors[j][1])
        transfers.append({"from":debtors[i][0],"to":creditors[j][0],"amount":f"{Decimal(amount)/100:.2f}"})
        debtors[i][1]-=amount; creditors[j][1]-=amount
        if debtors[i][1]==0: i+=1
        if creditors[j][1]==0: j+=1
    return {"total":f"{Decimal(total)/100:.2f}","per_person_share_cents":share,"assigned_share_cents":shares,"balances":{p:f"{Decimal(v)/100:.2f}" for p,v in balances.items()},"transfers":transfers}




if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description="Calculate equal-split repayments from local expense JSON.")
    parser.add_argument("input",type=Path,help="JSON file with participants and expenses")
    args=parser.parse_args()
    try:
        payload=json.loads(args.input.read_text(encoding="utf-8"))
        result=settle(payload["participants"],payload["expenses"])
    except (OSError,UnicodeError,json.JSONDecodeError,KeyError,TypeError,ValueError) as exc:
        print(json.dumps({"ok":False,"error":str(exc)},ensure_ascii=False)); raise SystemExit(2)
    print(json.dumps({"ok":True,**result},ensure_ascii=False,indent=2))
