import json
import os
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from crewai.tools import tool
from themes.themes import THEMES


@tool
def generate_presentation_tool(json_input: str, theme_name: str = "vibrant_orange") -> str:
    """
    Convert structured JSON input into a styled PowerPoint presentation.

    Args:
        json_input (str): A JSON string or Python list containing slide definitions.
            Each slide item should include:
                - type: str ("title", "section", "summary", or "content")
                - title: str
                - subtitle: Optional[str]
                - bullets: List[str]
                - notes: Optional[str]
        theme_name (str): Name of the visual theme to apply.
            Options: any key defined in themes.py

    Returns:
        str: The file path of the generated PowerPoint (.pptx) presentation.
    """
    # Parse JSON input safely
    try:
        slides_data = json.loads(json_input) if isinstance(json_input, str) else json_input
    except Exception as e:
        raise ValueError(f"Invalid JSON input: {e}")

    prs = Presentation()
    output_path = os.path.join(os.getcwd(), "summary_output.pptx")

    # Load theme safely
    theme = THEMES.get(theme_name, THEMES["vibrant_orange"])
    background_color = RGBColor(*theme["background_color"])
    title_color = RGBColor(*theme["title_color"])
    text_color = RGBColor(*theme["text_color"])
    font_name = theme["font_name"]

    def style_text_shape(shape, font_size=28, color=text_color, bold=False, align=None):
        """Helper to style text shapes consistently."""
        if not shape or not shape.text_frame:
            return
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(font_size)
                run.font.color.rgb = color
                run.font.bold = bold
            if align:
                paragraph.alignment = align

    # Generate slides based on type
    for slide_obj in slides_data:
        slide_type = slide_obj.get("type", "").lower()
        title = slide_obj.get("title", "")
        subtitle = slide_obj.get("subtitle", "")
        bullets = slide_obj.get("bullets", [])
        notes = slide_obj.get("notes", "")

        if slide_type == "title":
            # Title slide layout
            slide = prs.slides.add_slide(prs.slide_layouts[0])
            slide.shapes.title.text = title
            if len(slide.placeholders) > 1:
                slide.placeholders[1].text = subtitle or ""
            style_text_shape(slide.shapes.title, font_size=44, color=title_color, bold=True)

        elif slide_type == "section":
            # Section divider
            slide = prs.slides.add_slide(prs.slide_layouts[5])
            shape = slide.shapes.title
            shape.text = title
            style_text_shape(shape, font_size=40, color=title_color, bold=True, align=PP_ALIGN.CENTER)

        else:
            # Content or summary slides
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = background_color

            # Title
            slide.shapes.title.text = title
            style_text_shape(slide.shapes.title, font_size=36, color=title_color, bold=True)

            # Bullets
            if len(slide.placeholders) > 1:
                body_shape = slide.placeholders[1]
                tf = body_shape.text_frame
                tf.clear()
                for bullet in bullets:
                    p = tf.add_paragraph()
                    p.text = bullet
                    p.font.size = Pt(20)
                    p.font.color.rgb = text_color
                    p.space_after = Pt(8)

        # Speaker notes
        if notes:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = notes

    prs.save(output_path)
    return output_path
