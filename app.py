import streamlit as st
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from datetime import datetime
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

#pdfmetrics.registerFont(TTFont('MalgunGothic', 'C:/Windows/Fonts/malgun.ttf'))

# -----------------------------
# 입력
# -----------------------------
st.markdown("""
<h1 style='text-align: center;'>📘 수업 리포트 생성기</h1>
<p style='text-align: center; color: gray;'>
5초 만에 학부모용 리포트를 생성하세요
</p>
<hr>
""", unsafe_allow_html=True)

st.markdown("### 🧾 기본 정보")

name = st.text_input("학생명")
lesson = st.text_input("수업 내용")

st.markdown("### 📊 학습 평가")

col1, col2 = st.columns(2)

with col1:
    understanding = st.radio("이해도", ["높음", "보통", "부족"])

with col2:
    attitude = st.radio("태도", ["적극적", "보통", "소극적"])

st.markdown("### ✨ 상세 평가")

strengths = st.multiselect("강점", ["집중력 좋음", "이해 빠름", "참여도 높음"])


st.markdown("### 보완 필요")

mode = st.radio(
    "작성 방식 선택",
    ["자동 선택", "키워드 입력"]
)

if mode == "자동 선택":
    weak_vocab = st.selectbox("어휘", ["보통", "부족", "강화 필요"])
    weak_grammar = st.selectbox("문법", ["보통", "부족", "강화 필요"])
    weak_reading = st.selectbox("독해", ["보통", "부족", "강화 필요"])

elif mode == "키워드 입력":
    keyword = st.text_input("키워드 입력 (예: 시제 약함, 어휘 부족)")



video_link = st.text_input("수업 영상 링크 (선택)")

# -----------------------------
# 문장 생성 함수
# -----------------------------
def generate_text():
    # 수업 내용
    lesson_text = f"금일 수업에서는 {lesson}을 중심으로 학습을 진행하였습니다."

    # 이해도
    if understanding == "높음":
        u_text = "전반적인 이해도가 높고 개념을 잘 습득하는 모습을 보였습니다."
    elif understanding == "보통":
        u_text = "기본적인 개념은 이해하고 있으나 일부 보완이 필요합니다."
    else:
        u_text = "개념 이해에 다소 어려움을 보여 추가적인 반복 학습이 필요합니다."

    # 태도
    if attitude == "적극적":
        a_text = "수업에 적극적으로 참여하며 집중도가 높았습니다."
    elif attitude == "보통":
        a_text = "전반적으로 무난한 참여도를 보였습니다."
    else:
        a_text = "참여도가 다소 낮아 집중력 향상이 필요합니다."

    performance = f"{u_text} {a_text}"

    # 강점
    strength_map = {
        "집중력 좋음": "집중력이 좋고 수업 참여도가 높습니다.",
        "이해 빠름": "학습 내용에 대한 이해 속도가 빠릅니다.",
        "참여도 높음": "수업에 적극적으로 참여하는 태도가 우수합니다."
    }
    strength_text = "\n".join([strength_map[s] for s in strengths]) if strengths else "해당 없음"

    # 보완
    weak_map = {
        "발음": "발음 및 말하기 연습이 추가적으로 필요합니다.",
        "기초 부족": "기초 개념에 대한 반복 학습이 요구됩니다.",
        "문장 구성": "문장 구성 능력 향상이 필요합니다."
    }
    if mode == "자동 선택":
        weak_text = f"""어휘: {weak_vocab}<br/>
    문법: {weak_grammar}<br/>
    독해: {weak_reading}"""

    elif mode == "키워드 입력":
        weak_text = f"{keyword} 관련 보완이 필요합니다." if keyword else "보완 사항 없음"    


    # 다음 수업
    next_step = "다음 수업에서는 오늘 학습한 내용을 복습하고, 관련 문제 풀이를 통해 이해도를 강화할 예정입니다."

    return lesson_text, performance, strength_text, weak_text, next_step


# -----------------------------
# PDF 생성
# -----------------------------
def create_pdf():
    # 폰트 등록
    pdfmetrics.registerFont(TTFont('MalgunGothic', 'C:/Windows/Fonts/malgun.ttf'))

    styles = getSampleStyleSheet()

    # 스타일 커스터마이징
    styles["Title"].fontName = "MalgunGothic"
    styles["Title"].alignment = 1
    styles["Title"].fontSize = 20
    styles["Title"].leading = 24

    styles["Normal"].fontName = "MalgunGothic"
    styles["Normal"].leading = 16

    styles["Heading3"].fontName = "MalgunGothic"
    styles["Heading3"].spaceBefore = 12
    styles["Heading3"].spaceAfter = 6

    # 데이터 생성
    lesson_text, performance, strength_text, weak_text, next_step = generate_text()

    file_path = "report.pdf"
    doc = SimpleDocTemplate(file_path, pagesize=A4)

    content = []

    # 🔥 제목
    content.append(Paragraph("수업 리포트", styles["Title"]))
    content.append(Spacer(1, 20))

    # 🔥 학생 정보 박스 느낌
    info_line = f"학생명: {name} &nbsp;&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp; 수업일: {datetime.now().strftime('%Y-%m-%d')}"
    content.append(Paragraph("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", styles["Normal"]))
    content.append(Paragraph(info_line, styles["Normal"]))
    content.append(Paragraph("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", styles["Normal"]))
    content.append(Spacer(1, 16))

    # 🔥 섹션 함수
    def section(title, body):
        from reportlab.platypus import ListFlowable, ListItem

        content.append(Paragraph(title, styles["Heading3"]))
        content.append(Spacer(1, 6))

        content.append(
            ListFlowable(
                [ListItem(Paragraph(body, styles["Normal"]))],
                bulletType='bullet'
            )
        )

        content.append(Spacer(1, 18))    
        
    # 🔥 각 섹션
    section("수업 내용", lesson_text)
    section("학습 평가", performance)
    section("강점", strength_text)
    section("보완 필요", weak_text)
    section("다음 수업 계획", next_step)

    # 🔥 영상 (있을 때만)
    if video_link:
        section("수업 영상", video_link)

    doc.build(content)

    return file_path


# -----------------------------
# 버튼
# -----------------------------
if st.button("📄 PDF 생성"):
    if name and lesson:
        pdf_path = create_pdf()
        with open(pdf_path, "rb") as f:
            st.download_button("📥 다운로드", f, file_name="report.pdf")
    else:
        st.warning("학생명과 수업 내용을 입력하세요")