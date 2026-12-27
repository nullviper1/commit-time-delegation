"""Monochrome branching timeline for the repository."""

from pathlib import Path


def draw():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="392" viewBox="0 0 1320 392">
<title>Two jobs queued together. One loses approval, one keeps it.</title>
<rect width="1320" height="392" fill="white"/>
<g fill="black" font-family="Georgia,serif" font-size="36">
<text x="55" y="62">Two approvals. One withdrawal.</text>
<text x="1260" y="60" text-anchor="end" font-family="monospace" font-size="19">ADHITYA   /   SYSTEMS SECURITY</text>
<path d="M55 92H1260M55 345H1260" stroke="black"/>
<g fill="none" stroke="black" stroke-width="3">
<path d="M65 226H210L290 159H495 M210 226L290 293H1240"/>
<path d="M495 159H1240" stroke-dasharray="8 9"/>
<path d="M495 144V175M913 136V310" stroke-width="2"/></g>
<circle cx="210" cy="226" r="6"/><circle cx="695" cy="159" r="8"/>
<circle cx="1090" cy="293" r="8" fill="white" stroke="black" stroke-width="3"/>
<g font-size="22" text-anchor="middle" font-family="Arial,sans-serif">
<text x="126" y="207">Queued</text><text x="301" y="142">A</text><text x="301" y="325">B</text>
<text x="495" y="129">Withdraw A</text><text x="913" y="123">Tickets expire</text>
<text x="695" y="201">Withdrawn job allowed</text><text x="1090" y="270">Valid job refused</text>
<text x="495" y="328">60 min</text><text x="913" y="328">240 min</text></g>
<text x="55" y="376" font-family="monospace" font-size="18">ILLUSTRATIVE BATCH   /   FIXED LIFETIME   /   TIME AXIS NOT TO SCALE</text></g></svg>
"""
    Path("results/timeline.svg").write_bytes(svg.encode())
