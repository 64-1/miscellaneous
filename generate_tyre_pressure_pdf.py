"""Generate a PDF guide for checking tyre pressure on a 2025 Tata Harrier."""

from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


OUTPUT_FILE = "harrier_2025_tyre_pressure_guide.pdf"


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TitleBig",
            parent=styles["Title"],
            fontSize=22,
            leading=26,
            spaceAfter=12,
            textColor=colors.HexColor("#0B3D91"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="H2",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.HexColor("#0B3D91"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="Body",
            parent=styles["BodyText"],
            fontSize=11,
            leading=15,
            alignment=TA_LEFT,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Note",
            parent=styles["BodyText"],
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#444444"),
            leftIndent=8,
            spaceAfter=6,
        )
    )
    return styles


def bullet_list(items, styles):
    flows = [ListItem(Paragraph(text, styles["Body"]), leftIndent=12) for text in items]
    return ListFlowable(flows, bulletType="bullet", leftIndent=14, bulletFontSize=9)


def numbered_list(items, styles):
    flows = [ListItem(Paragraph(text, styles["Body"]), leftIndent=12) for text in items]
    return ListFlowable(flows, bulletType="1", leftIndent=18, bulletFontSize=10)


def make_pressure_table():
    data = [
        ["Condition", "Front (psi / kPa)", "Rear (psi / kPa)"],
        ["Normal load (1-3 occupants)", "32 psi / 220 kPa", "32 psi / 220 kPa"],
        ["Full load (5 occupants + luggage)", "34 psi / 235 kPa", "38 psi / 260 kPa"],
        ["Spare tyre", "60 psi / 415 kPa", "—"],
    ]
    table = Table(data, colWidths=[6.5 * cm, 5 * cm, 5 * cm], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B3D91")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 11),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 6),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONTSIZE", (0, 1), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT_FILE,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Tyre Pressure Guide - 2025 Tata Harrier",
        author="Maintenance Quick Guide",
    )
    styles = build_styles()
    story = []

    story.append(Paragraph("Tyre Pressure Check Guide", styles["TitleBig"]))
    story.append(Paragraph("2025 Tata Harrier", styles["H2"]))
    story.append(
        Paragraph(
            "A quick, step-by-step reference for checking and adjusting tyre "
            "pressure on the 2025 Tata Harrier. Always confirm the recommended "
            "values against the placard on the driver-side B-pillar or the "
            "owner's manual, as values may vary by tyre size and trim.",
            styles["Body"],
        )
    )
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("What You'll Need", styles["H2"]))
    story.append(
        bullet_list(
            [
                "A reliable tyre pressure gauge (digital or analog).",
                "A portable air compressor or access to a fuel-station air pump.",
                "The vehicle's owner's manual (for reference values).",
                "A pen or your phone to note down readings.",
            ],
            styles,
        )
    )

    story.append(Paragraph("Recommended Tyre Pressures", styles["H2"]))
    story.append(
        Paragraph(
            "Typical recommended values for the 2025 Tata Harrier (235/60 R18 "
            "and 235/55 R19 tyres). Always defer to the door-jamb placard for "
            "your specific trim.",
            styles["Body"],
        )
    )
    story.append(make_pressure_table())
    story.append(Spacer(1, 0.2 * cm))
    story.append(
        Paragraph(
            "Note: 1 bar ≈ 14.5 psi ≈ 100 kPa. Check pressure when tyres are "
            "<b>cold</b> (driven less than 2 km or parked for 3+ hours).",
            styles["Note"],
        )
    )

    story.append(Paragraph("Step-by-Step: Manual Check with a Gauge", styles["H2"]))
    story.append(
        numbered_list(
            [
                "Park on a level surface and ensure the tyres are cold.",
                "Remove the valve cap from one tyre and keep it somewhere safe.",
                "Press the gauge firmly onto the valve stem until the hissing "
                "stops and you get a stable reading.",
                "Compare the reading to the recommended value from the table "
                "above or the B-pillar placard.",
                "If pressure is low, add air in short bursts and re-check. "
                "If it is high, press the small pin in the valve to release air.",
                "Refit the valve cap and repeat for all four tyres (and the spare).",
            ],
            styles,
        )
    )

    story.append(Paragraph("Using the In-Car TPMS Display", styles["H2"]))
    story.append(
        Paragraph(
            "The 2025 Harrier is equipped with a Tyre Pressure Monitoring "
            "System (TPMS) that shows live readings on the infotainment screen.",
            styles["Body"],
        )
    )
    story.append(
        numbered_list(
            [
                "Switch the ignition to ON (engine running is fine).",
                "On the 12.3\" infotainment screen, tap <b>Menu &gt; Vehicle "
                "&gt; Tyre Pressure</b> (wording may vary slightly by "
                "software version).",
                "Note the live pressure value for each wheel (FL, FR, RL, RR).",
                "If any wheel shows a value outside the recommended range, "
                "adjust it using a compressor and confirm the new value on "
                "the display.",
                "After adjustment, drive for a few minutes to let the TPMS "
                "recalibrate, then re-check the display.",
            ],
            styles,
        )
    )

    story.append(PageBreak())

    story.append(Paragraph("Resetting the TPMS Warning", styles["H2"]))
    story.append(
        Paragraph(
            "If the low-pressure warning light stays on after you've corrected "
            "the pressures, perform a TPMS reset:",
            styles["Body"],
        )
    )
    story.append(
        numbered_list(
            [
                "Ensure all four tyres (and the spare, if monitored) are at "
                "the correct pressure.",
                "Turn the ignition to ON without starting the engine.",
                "On the infotainment, go to <b>Settings &gt; Vehicle &gt; "
                "TPMS &gt; Reset / Re-learn</b>.",
                "Confirm the reset. The system may ask you to drive above "
                "20 km/h for a few minutes to complete the re-learn.",
                "The warning light should turn off once the system has "
                "re-learned the new pressures.",
            ],
            styles,
        )
    )

    story.append(Paragraph("Best Practices", styles["H2"]))
    story.append(
        bullet_list(
            [
                "Check pressure at least <b>once a month</b> and before any "
                "long highway trip.",
                "Always measure when tyres are cold for an accurate reading.",
                "Inspect tyres visually for cuts, bulges, embedded objects, "
                "and uneven tread wear during each check.",
                "Don't forget the <b>spare tyre</b> — it needs a higher "
                "pressure (around 60 psi).",
                "Rotate tyres every 10,000 km to ensure even wear.",
                "Replace the valve caps after every check to keep dirt and "
                "moisture out of the valve.",
            ],
            styles,
        )
    )

    story.append(Paragraph("When to Seek Help", styles["H2"]))
    story.append(
        bullet_list(
            [
                "A tyre repeatedly loses pressure — there may be a slow leak.",
                "The TPMS warning persists after a correct reset.",
                "You notice sidewall damage, bulges, or deep tread cuts.",
                "Vibrations or pulling to one side while driving.",
            ],
            styles,
        )
    )
    story.append(
        Paragraph(
            "In any of the above cases, visit an authorised Tata Motors "
            "service centre or a trusted tyre specialist.",
            styles["Body"],
        )
    )

    story.append(Spacer(1, 0.6 * cm))
    story.append(
        Paragraph(
            "<i>Disclaimer: This guide is a general reference. Always follow "
            "the instructions in your 2025 Tata Harrier owner's manual and "
            "the pressure placard on your specific vehicle, as values can "
            "vary by trim, tyre size, and market.</i>",
            styles["Note"],
        )
    )

    doc.build(story)
    print(f"Wrote {OUTPUT_FILE}")


if __name__ == "__main__":
    build_pdf()
