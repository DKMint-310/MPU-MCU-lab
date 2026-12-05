from pathlib import Path
from docx import Document
from docx.shared import Inches, Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"E:\MPU-MCU\lab\lab 5")
OUT = ROOT / "Lab_5_Report_UART_ADC.docx"
LOGO = ROOT / "Debug" / "hcmut_logo_crop.png"
ST_URL = "https://www.st.com/resource/en/datasheet/cd00210843.pdf"
MANUAL_PATH = r"F:\Download\VXL_VDK_Lab5_UART.pdf"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=55, start=80, bottom=55, end=80):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + edge))
        if node is None:
            node = OxmlElement("w:" + edge)
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="D0D0D0", size="5"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def set_run_font(run, name="Times New Roman", size=10.5, bold=None, color=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def setup_paragraph(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=5, before=0, line=1.05):
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing = line
    pf.widow_control = True


def add_text(doc, text, bold_lead=None, after=5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    setup_paragraph(p, align, after)
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        set_run_font(r, bold=True)
        r = p.add_run(text[len(bold_lead):])
        set_run_font(r)
    else:
        r = p.add_run(text)
        set_run_font(r)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style="Heading 1" if level == 1 else "Heading 2")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(5 if level == 1 else 4)
    p.paragraph_format.space_after = Pt(5 if level == 1 else 3)
    r = p.add_run(text)
    set_run_font(r, size=13 if level == 1 else 11.5, bold=True)
    return p


def add_codebox(doc, code, font_size=8.1):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(6.45)
    cell = table.cell(0, 0)
    cell.width = Inches(6.45)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_shading(cell, "F8E9EE")
    set_cell_margins(cell, top=75, start=120, bottom=75, end=120)
    set_table_borders(table, color="C9B8BE", size="4")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(code)
    set_run_font(r, name="Courier New", size=font_size, color="21171A")
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_data_table(doc, headers, rows, widths, font_size=9.2):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.width = Inches(widths[i])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, "DCE6F1")
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        setup_paragraph(p, WD_ALIGN_PARAGRAPH.LEFT, 0, line=1.0)
        r = p.add_run(header)
        set_run_font(r, size=font_size, bold=True)
    set_repeat_table_header(table.rows[0])
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].width = Inches(widths[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cells[i])
            p = cells[i].paragraphs[0]
            setup_paragraph(p, WD_ALIGN_PARAGRAPH.LEFT, 0, line=1.0)
            r = p.add_run(value)
            set_run_font(r, size=font_size)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_page_field(p):
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_font(run, size=9)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    value = OxmlElement("w:t")
    value.text = "2"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(value)
    run._r.append(end)


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    rid = part.relate_to(url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rid)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rpr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rpr.append(underline)
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:ascii"), "Times New Roman")
    fonts.set(qn("w:hAnsi"), "Times New Roman")
    rpr.append(fonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")
    rpr.append(sz)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_contents_line(doc, title, page, indent=0):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.35), WD_TAB_ALIGNMENT.RIGHT)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(title)
    set_run_font(r, size=11, bold=(indent == 0))
    r = p.add_run("\t" + str(page))
    set_run_font(r, size=11)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(1.65)
sec.bottom_margin = Cm(1.6)
sec.left_margin = Cm(1.8)
sec.right_margin = Cm(1.7)
sec.header_distance = Cm(0.6)
sec.footer_distance = Cm(0.65)
sec.different_first_page_header_footer = True

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.05
for style_name in ("Heading 1", "Heading 2"):
    style = doc.styles[style_name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.color.rgb = RGBColor(0, 0, 0)

# Repeat the compact institutional header used in the Lab 4 report.
header = sec.header
header.is_linked_to_previous = False
ht = header.add_table(rows=1, cols=2, width=Inches(6.45))
ht.alignment = WD_TABLE_ALIGNMENT.CENTER
ht.autofit = False
ht.columns[0].width = Inches(0.48)
ht.columns[1].width = Inches(5.97)
for cell in ht.rows[0].cells:
    set_cell_margins(cell, top=0, start=0, bottom=25, end=0)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
ht.cell(0, 0).paragraphs[0].paragraph_format.space_after = Pt(0)
ht.cell(0, 0).paragraphs[0].add_run().add_picture(str(LOGO), width=Inches(0.36))
hp = ht.cell(0, 1).paragraphs[0]
hp.paragraph_format.space_after = Pt(0)
hp.paragraph_format.line_spacing = 1.0
for i, text in enumerate(("Ho Chi Minh City University of Technology", "Faculty of Computer Science and Engineering")):
    if i:
        hp.add_run().add_break()
    rr = hp.add_run(text)
    set_run_font(rr, name="Courier New", size=7.6)
set_table_borders(ht, color="FFFFFF", size="0")
header_p = header.paragraphs[0]
header_p.paragraph_format.space_after = Pt(0)
header_p.paragraph_format.line_spacing = 0.1

add_page_field(sec.footer.paragraphs[0])
add_page_field(sec.first_page_footer.paragraphs[0])
sec.first_page_footer.paragraphs[0].clear()
sec.first_page_header.paragraphs[0].clear()

# Cover page, following the sample Lab 4 report.
for _ in range(2):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
for line in (
    "VIETNAM NATIONAL UNIVERSITY HO CHI MINH CITY",
    "HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY",
    "FACULTY OF COMPUTER SCIENCE AND ENGINEERING",
):
    p = doc.add_paragraph()
    setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=4, line=1.0)
    set_run_font(p.add_run(line), size=11)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(28)
p.paragraph_format.space_after = Pt(28)
p.add_run().add_picture(str(LOGO), width=Inches(1.65))
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=12, before=5)
set_run_font(p.add_run("Microprocessors-Microcontrollers"), size=15, bold=True)
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=0, before=10)
set_run_font(p.add_run("Lab Report"), size=15, bold=True)
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=5)
set_run_font(p.add_run("Lab 5"), size=19, bold=True)
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=24)
set_run_font(p.add_run("UART Communication and ADC Sensor Reading"), size=12, bold=True)

cover_info = [
    ("Advisor(s):", "Phan Văn Sỹ"),
    ("Student(s):", "Vũ Đức Minh    2452774"),
    ("Class:", "CC01"),
]
for label, value in cover_info:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(1.18)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(1.1))
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_run_font(p.add_run(label), size=10.5)
    set_run_font(p.add_run("\t" + value), size=10.5)
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=0, before=44)
set_run_font(p.add_run("HO CHI MINH CITY, DECEMBER 2026"), size=10.5)

doc.add_page_break()

# Contents page.
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.CENTER, after=22, before=15)
set_run_font(p.add_run("Contents"), size=15, bold=True)
add_contents_line(doc, "1  Problem", 3)
add_contents_line(doc, "1.1  System configuration", 3, 0.25)
add_contents_line(doc, "1.2  UART reception and command parser", 4, 0.25)
add_contents_line(doc, "1.3  UART communication state machine", 5, 0.25)
add_contents_line(doc, "1.4  ADC conversion and scaling", 6, 0.25)
add_contents_line(doc, "1.5  Proteus simulation and results", 7, 0.25)
add_contents_line(doc, "Reference", 7)

# Page 3: problem and configuration.
doc.add_page_break()
add_heading(doc, "1 Problem", 1)
add_text(doc,
    "This lab implements a request-response protocol between a simulated terminal and an STM32F103C6. "
    "The terminal sends !RST#; the microcontroller samples ADC1 channel 0 and replies with !ADC=<value>#. "
    "The terminal confirms reception with !OK#. If no acknowledgement arrives within three seconds, "
    "the microcontroller retransmits the same saved packet. The implementation separates byte reception, "
    "command parsing and communication control into distinct steps, as required by the lab specification [1].")
add_heading(doc, "1.1 System configuration", 2)
add_text(doc, "The Proteus circuit uses the STM32F103C6, a Virtual Terminal, a 1 kΩ variable resistor and an op-amp voltage follower. The op-amp output is wired to PA0 as the ADC input. USART2 connects the MCU and terminal using crossed transmit and receive signals.")
add_data_table(doc,
    ["Module", "Pin or setting", "Purpose"],
    [
        ("USART2", "PA2 TX, PA3 RX", "Asynchronous terminal communication"),
        ("UART format", "9600 baud, 8 data bits, no parity, 1 stop bit", "Matches the Proteus terminal"),
        ("ADC1", "Channel 0 at PA0", "Reads the analog sensor voltage"),
        ("ADC mode", "Continuous conversion, right aligned", "Keeps the latest 12-bit sample available"),
        ("GPIO", "PA5 output", "Configured as the lab LED output; not used by the current protocol logic"),
        ("USART2 interrupt", "Enabled in NVIC", "Receives one byte at a time without polling"),
    ], [1.0, 2.55, 2.9], font_size=8.8)
add_text(doc, "Message exchange: terminal !RST#  →  MCU reads ADC  →  MCU sends !ADC=value#  →  terminal replies !OK#. If the reply is not received, the MCU keeps the original value and sends the same packet again after the timeout.", bold_lead="Message exchange:")

# Page 4: RX buffer and parser.
doc.add_page_break()
add_heading(doc, "1.2 UART reception and command parser", 2)
add_text(doc, "HAL_UART_RxCpltCallback() runs whenever USART2 receives one byte. The callback places that byte in a 32-slot circular buffer and immediately arms the next one-byte interrupt receive. One slot distinguishes the full and empty conditions, so the buffer can hold up to 31 unread bytes. The main loop drains the buffer and passes each byte to command_parser_fsm().")
add_codebox(doc, """void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance != USART2) return;
  uint8_t nextWrite = (rxWrite + 1U) % UART_RX_BUFFER_SIZE;
  if (nextWrite != rxRead)
  {
    rxBuffer[rxWrite] = rxByte;
    rxWrite = nextWrite;
  }
  HAL_UART_Receive_IT(huart, &rxByte, 1U);
}""", font_size=7.8)
add_text(doc, "The parser is a small finite-state machine. An exclamation mark starts a frame; characters are collected until # closes it. It returns COMMAND_RST for !RST# and COMMAND_OK for !OK#. Other frames are ignored. Parsing in the main loop keeps string comparisons out of the interrupt callback.")
add_codebox(doc, """if (byte == '!')
{
  length = 0U;
  reading = 1U;
}
else if (reading && byte == '#')
{
  reading = 0U;
  if (length == 3U && memcmp(command, "RST", 3U) == 0)
    return COMMAND_RST;
  if (length == 2U && memcmp(command, "OK", 2U) == 0)
    return COMMAND_OK;
}""", font_size=7.7)
add_text(doc, "If the ring buffer becomes full, the current callback drops the incoming byte and continues receiving. The short command frames used here fit easily during normal terminal operation; a production implementation could add an overflow counter or recovery flag.")

# Page 5: communication FSM.
doc.add_page_break()
add_heading(doc, "1.3 UART communication state machine", 2)
add_text(doc, "The communication FSM has two states. It accepts a new request only while waiting for a request. Once a packet has been sent, it retains the formatted response and waits for an acknowledgement or the retry timeout.")
add_data_table(doc,
    ["State", "Input or condition", "Action and next state"],
    [
        ("WAIT_REQUEST", "!RST#", "Read the current ADC value, format !ADC=value#, transmit it and enter WAIT_ACK."),
        ("WAIT_REQUEST", "Other input", "Ignore it and remain in WAIT_REQUEST."),
        ("WAIT_ACK", "!OK#", "Stop retransmitting and return to WAIT_REQUEST."),
        ("WAIT_ACK", "Less than 3 s elapsed", "Keep waiting; do not replace the saved packet."),
        ("WAIT_ACK", "3 s elapsed without ACK", "Retransmit the same saved packet and restart the timer."),
    ], [1.0, 1.55, 3.9], font_size=8.5)
add_text(doc, "The retry timer uses HAL_GetTick(), which counts milliseconds. The subtraction is unsigned, so the elapsed-time check also remains valid when the 32-bit millisecond counter wraps around.")
add_codebox(doc, """#define ACK_TIMEOUT_MS 3000U

/* On !RST#: sample once, save the packet, then send it. */
int length = snprintf(response, sizeof response, "!ADC=%lu#", value);
responseLength = (uint16_t)length;
state = WAIT_ACK;

/* While waiting for ACK: */
if (command == COMMAND_OK) state = WAIT_REQUEST;
else if (HAL_GetTick() - sentAt >= ACK_TIMEOUT_MS)
{
  HAL_UART_Transmit(uart, (uint8_t *)response, responseLength, 50U);
  sentAt = HAL_GetTick();
}""", font_size=7.8)
add_text(doc, "Because the ADC value is saved when !RST# is first handled, every retry contains the same reading. A later reading is taken only after the terminal acknowledges the current packet and sends another request.")

# Page 6: ADC.
doc.add_page_break()
add_heading(doc, "1.4 ADC conversion and scaling", 2)
add_text(doc, "ADC1 is configured for channel 0 on PA0, continuous conversion, software start and right alignment. main() starts the ADC once after peripheral initialization. On !RST#, the communication module waits for a conversion and reads HAL_ADC_GetValue(). snprintf() converts the integer result to ASCII before UART transmission.")
add_codebox(doc, """if (HAL_ADC_Start(&hadc1) != HAL_OK) Error_Handler();

/* Request handling */
if (HAL_ADC_PollForConversion(adc, 10U) != HAL_OK)
  return;
unsigned long value = HAL_ADC_GetValue(adc);
int length = snprintf(response, sizeof response, "!ADC=%lu#", value);""", font_size=8.0)
add_text(doc, "The STM32F103C6 ADC has 12-bit resolution, so the raw result ranges from 0 to 4095. For an input between ground and VREF+, an idealized conversion is ADC_code ≈ (Vin / VREF+) × 4095. The device datasheet specifies the ADC reference/input range up to VREF+, which must not exceed VDDA [2].")
add_text(doc, "Technical correction: the Lab 5 handout describes the ADC as 13-bit and uses 4096 as its maximum code. For this STM32F103C6, use 12 bits and a maximum code of 4095. With a 3.3 V reference, code 2048 is approximately a mid-scale input of 1.65 V; it is a raw count, not a voltage value.", bold_lead="Technical correction:")
add_text(doc, "The current project sets the ADC sampling time to 1.5 cycles. If the voltage at PA0 is stable but the reading fails to track the potentiometer, verify the analog net and supply/reference first; increasing the sampling time is also a reasonable test for a higher-impedance source.")

# Page 7: results, conclusion and references.
doc.add_page_break()
add_heading(doc, "1.5 Proteus simulation and results", 2)
add_text(doc, "The terminal is configured for 9600 baud, 8 data bits, no parity and one stop bit. The project has been run in Proteus. The observed terminal output confirms that a request produces a correctly framed ADC response; the analog value itself did not change during the reported potentiometer adjustment.")
add_data_table(doc,
    ["Check", "Expected result", "Observed result"],
    [
        ("Send !RST#", "One packet in the form !ADC=<value>#", "!ADC=2048# appeared in the Virtual Terminal."),
        ("Wait without !OK#", "After 3 s, resend the same packet and value", "Repeated !ADC=2048# messages were visible."),
        ("Adjust RV1", "ADC count should change as PA0 voltage changes", "The displayed count remained 2048; analog tracking is not yet verified."),
        ("Send !OK#", "Return to WAIT_REQUEST and stop retries", "Implemented in the FSM; a separate Proteus confirmation was not recorded."),
    ], [1.2, 2.45, 2.8], font_size=8.3)
add_heading(doc, "Conclusion", 2)
add_text(doc, "The USART2 request/response path and timeout retransmission are demonstrated in Proteus. The parser recognizes !RST# and !OK#, and the communication FSM preserves the same packet until acknowledgement. The remaining issue is the ADC reading staying at 2048 while RV1 is adjusted, so the report does not claim that the analog input has passed a variable-input test.")
add_text(doc, "Next check: measure the op-amp output and PA0 voltage while turning RV1, confirm both move together, confirm PA0 remains within the MCU ADC reference range, and then compare the raw terminal count with the voltage. If the voltage changes at PA0 but the code does not, try a longer ADC sampling time and recheck ADC channel configuration.")
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Reference")
set_run_font(r, size=10.5, bold=True)
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.LEFT, after=2, line=1.0)
set_run_font(p.add_run("[1] "), size=8.6, bold=True)
set_run_font(p.add_run("Microprocessors-Microcontrollers, Lab 5: UART, pp. 8-14. "), size=8.6)
set_run_font(p.add_run("Source file: " + MANUAL_PATH), size=8.2)
p = doc.add_paragraph()
setup_paragraph(p, WD_ALIGN_PARAGRAPH.LEFT, after=0, line=1.0)
set_run_font(p.add_run("[2] "), size=8.6, bold=True)
set_run_font(p.add_run("STMicroelectronics, STM32F103x4/x6 datasheet, DS5936, ADC specifications. "), size=8.6)
add_hyperlink(p, "Official datasheet", ST_URL)

doc.core_properties.title = "Lab 5 Report: UART Communication and ADC Sensor Reading"
doc.core_properties.subject = "Microprocessors-Microcontrollers Lab 5"
doc.core_properties.author = "Vu Duc Minh"
doc.core_properties.keywords = "STM32F103C6, USART2, ADC1, Proteus"

doc.save(OUT)
print(OUT)
