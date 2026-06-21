import json
from openai import OpenAI
from config import Config

# Initialize OpenAI Client (will be disabled if key is missing)
def get_openai_client():
    if not Config.OPENAI_API_KEY:
        return None
    try:
        return OpenAI(api_key=Config.OPENAI_API_KEY)
    except Exception:
        return None

def generate_calligraphy_plan(topic, ratio):
    """
    Generates a planning document and draft ideas based on a topic and layout ratio.
    ratio: 'portrait' | 'landscape' | 'square'
    """
    client = get_openai_client()
    
    if client:
        try:
            # Map ratio text to standard keys
            ratio_val = ratio if ratio in ['portrait', 'landscape', 'square'] else 'portrait'
            
            system_prompt = """
You are a master calligrapher and artwork planner. Your task is to design a detailed planning proposal for a calligraphy artwork based on a given topic and ratio.
You must respond with a JSON object ONLY, containing no code blocks or markdown wrappers (do not wrap in ```json).

The output JSON structure MUST look EXACTLY like this:
{
  "intent": "작품의 감정적, 기획적 의도 설명 (한국어로 자세히 작성)",
  "concept": "서체 스타일(예: 거칠고 강한 획, 부드럽고 흘림체 등)과 구도적 컨셉 설명 (한국어로 자세히 작성)",
  "colors": [
    {"name": "색상 이름", "hex": "#HEX코드", "description": "이 색상을 작품에서 어떻게 활용할지에 대한 디자인적 설명"}
  ],
  "phrases": [
    {"type": "short", "text": "주제에 어울리는 짧고 강렬한 문구 (10자 내외)"},
    {"type": "poetic", "text": "주제에 어울리는 서정적이고 시적인 문구 (10-25자)"},
    {"type": "exhibition", "text": "전시용 또는 긴 레이아웃용 문구 (20-40자)"}
  ],
  "symbols": [
    {"name": "상징 오브제 이름", "description": "이 상징물이 주제와 어떻게 연결되는지, 그림/여백으로 어떻게 배치할지 설명"}
  ],
  "layout": {
    "ratio": "portrait" or "landscape" or "square" (must match the input ratio),
    "elements": [
      {"type": "main_text", "x": 10, "y": 25, "width": 80, "height": 30, "desc": "메인 서예 글씨 배치 비율 및 세부 서체 기법 설명 (x, y, width, height는 0-100 사이의 정수)"},
      {"type": "sub_text", "x": 65, "y": 75, "width": 25, "height": 10, "desc": "보조 설명글이나 낙관 도장 배치 설명 (x, y, width, height는 0-100 사이의 정수)"},
      {"type": "symbol", "x": 15, "y": 60, "width": 30, "height": 30, "desc": "상징물/삽화가 들어갈 여백이나 연한 먹선 위치 설명 (x, y, width, height는 0-100 사이의 정수)"}
    ],
    "gaze_flow": "시선이 어디서 시작해서 어디로 향하는지 시선의 흐름과 구도적 안정감 설명"
  }
}

Ensure all elements have distinct, logical x, y, width, and height values that correspond to the ratio (e.g. for landscape, elements are spread horizontally; for portrait, vertically; for square, balanced and centered).
"""
            
            user_prompt = f"Topic: {topic}\nRatio: {ratio_val}"
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # Fast and effective
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content.strip()
            # Verify parsing
            return json.loads(result_text)
        except Exception as e:
            print(f"OpenAI Generation Error: {e}. Falling back to mock data.")
            return get_mock_calligraphy_plan(topic, ratio)
    else:
        # Fallback to mock data
        return get_mock_calligraphy_plan(topic, ratio)

def get_mock_calligraphy_plan(topic, ratio):
    """
    A fallback mock generator providing detailed, high-quality, relevant results in Korean.
    """
    ratio_val = ratio if ratio in ['portrait', 'landscape', 'square'] else 'portrait'
    
    # Categorized Mock database
    # 1. Love / Family
    # 2. Hope / New Start
    # 3. Comfort / Rest
    # 4. Waiting / Yearning
    # 5. Default
    
    love_keywords = ["사랑", "가족", "부모", "엄마", "아빠", "어머니", "아버지", "연인", "친구", "우정", "순애"]
    hope_keywords = ["희망", "새로운", "시작", "봄", "꽃", "아침", "새해", "꿈", "내일", "미래", "청춘"]
    comfort_keywords = ["위로", "휴식", "바람", "쉼", "아픔", "슬픔", "위안", "괜찮", "토닥", "응원", "바다"]
    waiting_keywords = ["기다림", "그리움", "시간", "기억", "추억", "밤", "별", "달", "가을", "겨울", "노을"]
    
    topic_lower = topic.lower()
    
    category = "default"
    if any(k in topic_lower for k in love_keywords):
        category = "love"
    elif any(k in topic_lower for k in hope_keywords):
        category = "hope"
    elif any(k in topic_lower for k in comfort_keywords):
        category = "comfort"
    elif any(k in topic_lower for k in waiting_keywords):
        category = "waiting"
        
    # Generate layout coordinates based on ratio
    if ratio_val == 'portrait':
        elements = [
            {"type": "main_text", "x": 15, "y": 20, "width": 70, "height": 40, "desc": "작품의 중앙 상단에 큰 획으로 굵고 웅장하게 서체를 작성합니다. 상단 여백을 충분히 두어 시원한 느낌을 강조합니다."},
            {"type": "symbol", "x": 25, "y": 60, "width": 50, "height": 20, "desc": "하단 메인 글씨 아래에 옅은 수묵이나 여백을 활용해 은은하게 상징 오브제를 배치하여 깊이를 줍니다."},
            {"type": "sub_text", "x": 60, "y": 80, "width": 25, "height": 10, "desc": "우측 하단에 낙관 도장과 함께 작고 단정한 흘림체로 보조 서명(일시, 작가명)을 배치합니다."}
        ]
        gaze_flow = "시선이 중앙 상단 메인 글씨의 첫 획에서 시작하여 수직으로 내려와 상징 오브제를 거쳐 우측 하단의 낙관으로 편안하게 떨어집니다."
    elif ratio_val == 'landscape':
        elements = [
            {"type": "main_text", "x": 10, "y": 25, "width": 55, "height": 50, "desc": "좌측에서 중앙에 이르기까지 가로로 긴 흐름을 타는 흘림체를 사용해 동적인 율동감을 표현합니다."},
            {"type": "symbol", "x": 70, "y": 20, "width": 20, "height": 50, "desc": "우측 여백에 주제와 어울리는 섬세한 세밀화나 낙관성 심볼을 크게 배치해 여백의 미를 살립니다."},
            {"type": "sub_text", "x": 70, "y": 75, "width": 20, "height": 15, "desc": "상징물 아래 여백에 균형을 맞추어 보조 문구와 낙관을 가로로 정렬해 마무리합니다."}
        ]
        gaze_flow = "시선이 좌측의 시작 필체에서 우측으로 가로질러 부드럽게 이동하고, 마지막에 우측의 상징물과 낙관을 아우르며 끝이 납니다."
    else: # square
        elements = [
            {"type": "main_text", "x": 15, "y": 15, "width": 70, "height": 50, "desc": "정사각형 중앙을 꽉 채우는 구조로, 원형 구도를 연상케 하듯 둥글고 유연한 서체로 배치해 안정감을 극대화합니다."},
            {"type": "symbol", "x": 20, "y": 65, "width": 30, "height": 25, "desc": "좌측 하단 모서리 부근에 연한 채색 기법의 오브제를 배치하여 전체적인 무게 중심을 잡아줍니다."},
            {"type": "sub_text", "x": 60, "y": 70, "width": 25, "height": 20, "desc": "우측 하단에 메인 글씨와 조화를 이루도록 대칭적인 균형을 이루며 낙관과 서명을 올립니다."}
        ]
        gaze_flow = "시선이 화면 정중앙에 집중된 뒤 사방의 여백으로 뻗어 나가며, 좌측 하단의 은은한 심볼에서 우측 하단 낙관으로 부드럽게 안착합니다."

    # Theme details
    if category == "love":
        intent = f"'{topic}'(사랑)이라는 깊고 온화한 감정을 따뜻한 붓놀림으로 시각화하고자 합니다. 받는 이에게 전해지는 편안함과 진심 어린 감정의 울림을 담아냅니다."
        concept = "글씨의 모서리를 둥글고 부드럽게 표현하여 모성애나 깊은 헌신을 연상시킵니다. 획과 획 사이를 촘촘히 엮어 유대감을 시각화하고 갈필(메마른 붓)보다는 윤필(촉촉한 붓)을 주선율로 삼습니다."
        colors = [
            {"name": "따스한 먹색 (Soft Ink Black)", "hex": "#1E1E1E", "description": "전체 글씨의 기본 뼈대가 되는 따뜻하고 부드러운 느낌의 연한 먹색"},
            {"name": "살구빛 홍색 (Peach Pink)", "hex": "#FFB3A7", "description": "오브제나 낙관 주변에 번지듯 채색하여 따뜻하고 포근한 사랑의 감성을 더해주는 포인트 색상"},
            {"name": "은은한 베이지 (Warm Beige)", "hex": "#F5EFEB", "description": "한지 본연의 따스한 질감을 담아 넉넉한 안정감을 제공하는 배경 톤"}
        ]
        phrases = [
            {"type": "short", "text": "너를 향한 내 사랑"},
            {"type": "poetic", "text": "가장 아름다운 꽃은 내 마음에 피어난 그대입니다"},
            {"type": "exhibition", "text": "모진 바람 불어와 세상이 흔들려도, 내 품 안의 그대만은 영원히 안아주리라"}
        ]
        symbols = [
            {"name": "따스한 등불 (Warm Lantern)", "description": "사랑하는 이의 길을 묵묵히 비춰주는 상징물로, 연한 먹선과 붉은빛 노란색을 퍼지듯 채색하여 좌측 하단에 작게 배치합니다."}
        ]
    elif category == "hope":
        intent = f"'{topic}'(희망/새로운 시작)이 주는 밝은 에너지와 역동성을 표현합니다. 어둠을 뚫고 솟아오르는 새벽빛처럼, 생명력이 넘치는 붓 터치로 새 출발의 설렘과 용기를 담아냅니다."
        concept = "속도감 있는 필체와 과감한 갈필(거친 터치)을 사용하여 뻗어나가는 힘을 강조합니다. 자음과 모음의 비례를 길게 늘려 상승하는 느낌을 유도하며, 강약을 확실히 주어 율동감을 높입니다."
        colors = [
            {"name": "짙은 청먹색 (Indigo Black)", "hex": "#0D1B2A", "description": "새벽하늘을 연상시키는 맑고 푸른 기가 도는 깊은 청색 먹"},
            {"name": "새벽 일출색 (Sunrise Yellow)", "hex": "#FFB703", "description": "어둠을 뚫고 나오는 햇살을 닮은 선명한 노란색으로, 글씨의 획 일부나 오브제에 강렬한 악센트로 사용"},
            {"name": "연한 하늘빛 (Ice Blue)", "hex": "#E0FBFC", "description": "새로운 시작의 청량함과 신비로움을 주는 맑고 깨끗한 여백 배경 톤"}
        ]
        phrases = [
            {"type": "short", "text": "날아올라, 찬란하게"},
            {"type": "poetic", "text": "길가에 피어난 풀잎 하나에도 내일의 눈부신 햇살이 깃들기를"},
            {"type": "exhibition", "text": "겨울의 두꺼운 대지를 뚫고 올라오는 봄날의 새싹처럼, 마침내 너의 꿈은 찬란히 꽃피우리라"}
        ]
        symbols = [
            {"name": "비상하는 깃털 / 새싹 (Rising Sprout)", "description": "희망찬 비상과 성장을 뜻하는 깃털이나 새싹을 단순화한 선으로 표현하여, 메인 글씨가 위로 뻗어나가는 획 주위에 배치합니다."}
        ]
    elif category == "comfort":
        intent = f"'{topic}'(위로/휴식)을 통해 지친 마음에 안식을 전하고 토닥이는 여백을 연출합니다. 강하게 주장하기보다는 스며들듯 스치는 바람처럼 마음의 짐을 덜어주는 흐름을 유도합니다."
        concept = "획의 굵기 변화를 최소화하고 속도를 늦추어 차분하고 정적인 느낌을 살립니다. 획 끝을 길게 흘리지 않고 지그시 눌러 마감하여 감정을 누그러뜨리며 글씨 크기를 전체적으로 아담하게 배치합니다."
        colors = [
            {"name": "차분한 잿빛 먹 (Ash Charcoal)", "hex": "#3A3A3C", "description": "날카로움을 덜어내고 쉼표 같은 잿빛이 도는 차분하고 묵직한 서체용 먹색"},
            {"name": "새벽안개 솔잎색 (Forest Green)", "hex": "#4A5759", "description": "마음의 평화를 주는 톤다운된 그린 그레이 색상으로 상징물이나 낙관 밑바탕에 스며들듯 배치"},
            {"name": "부드러운 한지색 (Soft Rice Paper)", "hex": "#FAF6F0", "description": "눈의 피로를 덜어주고 보는 이에게 쉼을 주는 따스하고 명도가 높은 크림색 배경 톤"}
        ]
        phrases = [
            {"type": "short", "text": "쉬어가도 괜찮아"},
            {"type": "poetic", "text": "바람이 불어오는 곳으로 마음 한 자락 기대어 봅니다"},
            {"type": "exhibition", "text": "끝나지 않을 것 같던 차가운 밤도 결국 스러지고, 고요히 너의 마음에 따스한 평화가 깃들기를"}
        ]
        symbols = [
            {"name": "쉼표 나무 / 물방울 (Resting Tree Leaf)", "description": "한 그루의 작은 나무나 떨어지는 잎새를 단순화한 일러스트로, 여백을 많이 남긴 뒤 한쪽에 외롭지 않게 가볍게 채색해 얹습니다."}
        ]
    elif category == "waiting":
        intent = f"'{topic}'(기다림/그리움)의 쓸쓸하면서도 서정적인 분위기를 연출합니다. 흘러가는 시간 속에서 누군가를 그리워하고 소망하는 아련한 감성의 파장을 은은하게 시각화합니다."
        concept = "가늘고 길게 늘어지는 선을 사용하여 그리움의 애틋함을 자아냅니다. 물기를 많이 머금은 번짐 효과(발묵)를 적극적으로 활용해 아련하게 흐려지는 배경을 구상하고 낙관은 멀리 두어 거리감을 연출합니다."
        colors = [
            {"name": "아련한 흑청색 (Midnight Navy)", "hex": "#1A2536", "description": "가장 깊은 기다림의 밤을 품고 있는 듯한 신비롭고 아련한 네이비 블루 계열의 먹색"},
            {"name": "노을빛 황토색 (Dusk Amber)", "hex": "#DDA15E", "description": "그리움 속 어린 기억의 따스함을 은유하는 노을빛 황토색으로 은은한 수채 터치"},
            {"name": "새벽 밤하늘색 (Soft Slate Gray)", "hex": "#EDF2F4", "description": "달빛이 스며든 푸르스름하고 은은한 미색의 밤하늘 배경"}
        ]
        phrases = [
            {"type": "short", "text": "너를 기다리는 밤"},
            {"type": "poetic", "text": "별빛이 쏟아져 내리는 길목에서 그대 이름을 나지막이 불러봅니다"},
            {"type": "exhibition", "text": "기다림이란 시간의 강을 건너 그대에게 닿을 때까지, 내 마음은 매일 밤 밤하늘에 별빛으로 띄워집니다"}
        ]
        symbols = [
            {"name": "시간의 시계 / 별자리 (Astral Constellation)", "description": "우측 상단 혹은 좌측 빈 곳에 은하수처럼 수놓인 점이나 가느다란 모래시계를 연한 골드나 회색 선으로 얇게 그려 그리움의 깊이를 더합니다."}
        ]
    else: # default / custom interpolation
        # Try to make customized default output based on the user's topic
        intent = f"'{topic}'이(가) 내포한 고유의 가치를 예술적인 서예 작품으로 재구성합니다. 주제어가 가진 현대적 의미와 동양적 서예 미학을 결합하여 개성 있고 세련된 여백을 창조하고자 합니다."
        concept = "현대적 감성의 캘리그라피 서체를 적용하며 가독성이 높으면서도 붓터치의 날카로운 갈필을 조화롭게 대비시킵니다. 여백은 과감히 넓게 비우고, 핵심 키워드가 되는 한 글자를 크게 강조하여 임팩트를 줍니다."
        colors = [
            {"name": "세련된 칠흑색 (Jet Black)", "hex": "#111111", "description": "현대적인 모던함을 표현할 수 있는 깊고 선명한 칠흑색 먹색"},
            {"name": "조화로운 적색 (Accent Red)", "hex": "#C91818", "description": "작품의 포인트를 찍어주는 낙관이나 획 끝부분에 어울리는 명도가 높은 빨간색"},
            {"name": "크림 화이트 (Warm Cream)", "hex": "#FAF9F6", "description": "전통적인 한지보다 깔끔하고 전시용 캔버스에 어울리는 고급스러운 미색"}
        ]
        phrases = [
            {"type": "short", "text": f"오직, {topic}"},
            {"type": "poetic", "text": f"내 안의 숨겨진 울림이 {topic}(으)로 피어나는 날"},
            {"type": "exhibition", "text": f"마음 깊은 곳에서 길어 올려진 하나의 문장이 세상에 온전히 전해져 당신의 하루를 비추기를"}
        ]
        symbols = [
            {"name": "추상적인 먹선 (Abstract Ink Line)", "description": "현대적인 붓 터치의 흔적을 추상적인 먹선으로 시각화하여, 글씨의 역동적인 궤적을 서포트해 줍니다."}
        ]

    # Assembly into response JSON
    return {
        "intent": intent,
        "concept": concept,
        "colors": colors,
        "phrases": phrases,
        "symbols": symbols,
        "layout": {
            "ratio": ratio_val,
            "elements": elements,
            "gaze_flow": gaze_flow
        }
    }
