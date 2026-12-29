"""Exact arithmetic teaching steps, independent of Gemini paraphrasing.

The same checked numeric parameters supply the source answer and visible
calculation. No expression is evaluated from untrusted text.
"""
from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class Calculation:
    answer: str
    steps: tuple

def _fmt(n):
    n=Fraction(n)
    if n.denominator==1:return str(n.numerator)
    if n.denominator==2:
        sign="-" if n<0 else ""
        return sign+str(abs(n.numerator)//2)+".5"
    return f"{n.numerator}/{n.denominator}"

def percentage(total,rate,unit=''):
    product=total*rate
    result=_fmt(Fraction(product,100))
    return Calculation(result,("Part = total × percentage ÷ 100",
        f"Part = {total} × {rate} ÷ 100", f"Part = {product} ÷ 100",f"Part = {result}"+(" "+unit if unit else "")))

def average(a,b,unit=''):
    total=a+b
    result=_fmt(Fraction(total,2))
    return Calculation(result,("Average = sum of values ÷ number of values",
        f"Sum = {a} + {b} = {total}",f"Average = {total} ÷ 2",f"Average = {result}"+(" "+unit if unit else "")))

def ratio(total,a,b,currency=''):
    parts=a+b
    unit=Fraction(total,parts)
    result=_fmt(unit*a)
    return Calculation(result,("Share = value of one part × required parts",
        f"Total parts = {a} + {b} = {parts}",f"One part = {currency}{total} ÷ {parts} = {currency}{_fmt(unit)}",
        f"First share = {currency}{_fmt(unit)} × {a} = {currency}{result}"))

def profit(cost,sale):
    gain=sale-cost
    result=_fmt(Fraction(gain*100,cost))+"%"
    return Calculation(result,("Profit % = profit ÷ cost price × 100",
        f"Profit = ₹{sale} − ₹{cost} = ₹{gain}",f"Profit % = {gain} × 100 ÷ {cost}",
        f"Profit % = {gain*100} ÷ {cost} = {result}"))

def work(workers,alone):
    result=_fmt(Fraction(alone,workers))
    return Calculation(result,("Equal workers: time together = time alone ÷ workers",
        f"Combined work rate = {workers}/{alone} task per day",
        f"Time together = {alone} ÷ {workers}",f"Time together = {result} days"))
