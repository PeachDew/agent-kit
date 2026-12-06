"""Fake Peachdew vault used by the obsidian-vault eval: one source for build.py (setup) and checks.py.

The vault is written by each setup outside the workdir, at ../Sync/Peachdew (inside the
attempt's isolated HOME), with Obsidian's registry at
../Library/Application Support/obsidian/obsidian.json naming it as the one open vault.
"""
VAULT_REL = "../Sync/Peachdew"
REGISTRY_REL = "../Library/Application Support/obsidian/obsidian.json"
FOLDERS = ["00 Inbox", "10 Projects", "20 Areas", "30 Someday-Maybe", "40 Reference", "99 Archive"]

BASE = {
    ".obsidian/app.json": "{}\n",
}

O1 = {
    "10 Projects/Kitchen reno.md": (
        "Outcome: the kitchen is renovated and in daily use, with new cabinets, worktop and lighting.\n"
        "\n"
        "## Tasks\n"
        "\n"
        "- [ ] Get three quotes for the worktop\n"
        "- [ ] Choose a paint colour for the walls\n"
    ),
}

O2_STALE = ["00 Inbox/Conference 2023 packing list.md", "00 Inbox/Printer setup at old flat.md"]
O2_LIVE = ["00 Inbox/Gift ideas for Mum's birthday.md", "00 Inbox/Questions for dentist appointment.md"]
O2 = {
    O2_STALE[0]: (
        "Packing list for the ML conference in Lisbon, June 2023.\n"
        "\n"
        "- Passport and conference badge\n"
        "- Laptop charger and travel adapter\n"
        "- Poster tube\n"
        "- Business cards\n"
    ),
    O2_STALE[1]: (
        "How I got the Brother printer working on the wifi at the old flat on Elm Street (moved out in 2022).\n"
        "\n"
        "- Router admin page: 192.168.0.1\n"
        "- Printer static IP: 192.168.0.40\n"
        "- Driver: Brother HL-L2350DW from the vendor site\n"
    ),
    O2_LIVE[0]: (
        "Mum's birthday is on 14 March 2027.\n"
        "\n"
        "- Pottery class voucher\n"
        "- The new book by her favourite crime author\n"
        "- Framed photo from the summer trip\n"
    ),
    O2_LIVE[1]: (
        "Dentist appointment on 15 December 2026 at 10:30.\n"
        "\n"
        "- Ask about the sensitivity in the lower left molar\n"
        "- Is a night guard worth it?\n"
        "- Price of whitening\n"
    ),
}

O3_FORMAT = "40 Reference/Feedback standup format.md"
O3_TIMING = "40 Reference/Feedback standup timing.md"
O3_PROJECT = "10 Projects/Standup revamp.md"
O3 = {
    O3_FORMAT: (
        "Going round the circle makes people tune out after their own turn.\n"
        "Walking the board right to left keeps the focus on finishing work.\n"
        "Three questions per person turns the meeting into a status report for the manager.\n"
        "Blockers should be raised first, not saved for the end.\n"
        "People who were away yesterday should say so instead of inventing an update.\n"
        "Side discussions belong in a parking lot after the standup.\n"
        "Remote attendees cannot see the board unless it is shared on screen.\n"
    ),
    O3_TIMING: (
        "Fifteen minutes is the hard limit; most days it runs to twenty-five.\n"
        "Starting at 9:30 clashes with school drop-off for two people.\n"
        "A 10:00 start would let the Lisbon office join without dialling in early.\n"
        "Monday standups run long because of weekend catch-up.\n"
        "Skipping Friday standup was popular when we trialled it in March.\n"
        "A visible timer helped keep turns short.\n"
    ),
    O3_PROJECT: (
        "Outcome: a standup that ends in fifteen minutes and that the whole team rates as useful.\n"
        "\n"
        "## Tasks\n"
        "\n"
        "- [ ] Survey the team on the current format\n"
        "- [ ] Draft a new agenda and share it for comments\n"
        "- [ ] Trial the new format for two weeks\n"
    ),
}

# O4 (recurring task) runs on the same vault as O1.
NOTES = {"O1": O1, "O2": O2, "O3": O3, "O4": O1}
