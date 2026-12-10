# ============================================================================
# LUNA VEGA - Z-IMAGE-TURBO PRODUCTION (200 IMAGES)
# Full content library generation for Luna Vega launch
# Uses WINNING settings from guidance scale test
# Time: ~2.5-3.5 hours for 200 images
# ============================================================================

import torch
import os
from diffusers import ZImagePipeline
from PIL import Image
import zipfile
from datetime import datetime
from IPython.display import FileLink, display

# ============================================================================
# CONFIGURATION - OPTIMIZE AFTER GUIDANCE TEST
# ============================================================================

MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"
HF_TOKEN = os.environ.get("HF_TOKEN", "")
OFFLOAD_DIR = "/kaggle/working/offload"
OUTPUT_DIR = "/kaggle/working/luna_vega_production_200"

# === UPDATE THESE AFTER GUIDANCE TEST ===
GUIDANCE_SCALE = 0.0  # ← Change based on test results (0.0, 0.3, or 0.5)
NUM_INFERENCE_STEPS = 9  # Can increase to 11-13 if quality improvement worth time
RESOLUTION = 1024
SEED_BASE = 42

print("🚀 LUNA VEGA - Z-IMAGE-TURBO PRODUCTION (200 IMAGES)")
print("=" * 80)
print(f"   Model: {MODEL_ID}")
print(f"   Guidance Scale: {GUIDANCE_SCALE} (UPDATE AFTER TEST)")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Target: 200 images across 6 categories")
print(f"   Estimated time: ~2.5-3.5 hours")
print("=" * 80)

# ============================================================================
# CELL 1: LOAD MODEL
# ============================================================================
print("\n📦 CELL 1: LOADING MODEL")
print("=" * 80)

os.makedirs(OFFLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\n⏳ Initializing {MODEL_ID}...")

if 'pipe' in locals():
    del pipe
torch.cuda.empty_cache()

try:
    print("⏳ Loading model (no device_map)...")
    pipe = ZImagePipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        token=HF_TOKEN,
    )
    print("✅ Loaded with bfloat16")
    
    print("\n⏳ Enabling sequential CPU offload...")
    pipe.enable_sequential_cpu_offload(gpu_id=0)
    print("✅ Sequential offloading enabled!")
    
    print(f"\n✅ Model loaded successfully!")
    print(f"   Ready to generate 200 images at {RESOLUTION}x{RESOLUTION}")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    raise

# ============================================================================
# CELL 2: LUNA VEGA PERSONA
# ============================================================================
print("\n🎨 CELL 2: LUNA VEGA PERSONA")
print("=" * 80)

LUNA_BASE = """
luna_vega, stunningly beautiful 24-year-old woman, Mediterranean Spanish heritage,
oval face shape, large expressive hazel eyes (green-brown heterochromia), long thick eyelashes,
well-defined arched eyebrows (dark brown), straight refined nose, high prominent cheekbones,
full luscious lips (natural pink), defined cupid's bow, strong jawline,
smooth porcelain skin texture with natural pores,
long wavy dark brown hair (chestnut with auburn highlights),
athletic curvy feminine physique, toned arms, defined collarbones,
height 5'7" (170cm), elegant posture, confident gaze
"""

REALISM_BOOSTERS = """
(masterpiece, best quality, ultra-detailed photograph:1.3), 
shot on Sony A7R IV, 85mm f/1.4 GM lens, 
natural skin texture, visible pores, subtle imperfections, 
freckles, fine lines, natural redness, unretouched, 
authentic documentary style, realistic lighting, natural shadows,
film grain, no plastic skin, no airbrushing, no cartoon look,
grounded realistic look, no AI glow, no dreamy effect,
candid moment, unposed, natural expression
"""

print("✅ Luna Vega persona + realism boosters loaded")

# ============================================================================
# CELL 3: EXPANDED PROMPT LIBRARY (200 IMAGES)
# ============================================================================
print("\n📝 CELL 3: LOADING PROMPT LIBRARY (200 IMAGES)")
print("=" * 80)

PROMPTS = {
    "portrait": [
        f"{LUNA_BASE}, professional headshot portrait, studio softbox lighting, neutral gray background, direct eye contact, subtle closed-mouth smile, confident expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, close-up portrait, golden hour sunlight, warm glow, outdoor natural setting, soft breeze blowing hair, dreamy expression looking into distance, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, dramatic portrait, Rembrandt lighting, chiaroscuro effect, dark moody background, intense gaze, mysterious atmosphere, film noir aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, natural makeup look, fresh faced, morning light through window, bedroom setting, casual intimate vibe, soft smile, relaxed pose, lifestyle portrait, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, glamorous portrait, red lipstick, smoky eye makeup, evening gown, elegant updo hairstyle, sophisticated luxury, high fashion aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, athletic portrait, sportswear outfit, gym setting, determined expression, sweat on skin, post-workout glow, fitness motivation aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, artistic portrait, silhouette against sunset, profile view, wind-swept hair, dramatic sky, emotional evocative, fine art photography, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, corporate business portrait, professional blazer, office environment, confident power pose, executive presence, leadership qualities, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, casual selfie portrait, phone camera angle, natural lighting, bedroom background, relaxed genuine smile, everyday authentic moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, vintage film portrait, Kodak Portra aesthetic, warm tones, slight film grain, nostalgic mood, timeless classic look, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, editorial fashion portrait, vogue magazine style, dramatic lighting, bold makeup, avant-garde styling, high-end fashion editorial, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, environmental portrait, urban street background, city life context, confident stride, metropolitan aesthetic, modern woman, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, black and white portrait, monochrome photography, dramatic contrast, timeless elegance, classic Hollywood glamour, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bokeh portrait, shallow depth of field, creamy background blur, sharp focus on eyes, professional portrait photography, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, natural light portrait, window light, soft diffused illumination, gentle shadows, serene peaceful expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, high-key portrait, bright lighting, minimal shadows, clean fresh look, commercial beauty photography, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, low-key portrait, dramatic shadows, moody atmosphere, mysterious vibe, artistic chiaroscuro lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, outdoor adventure portrait, mountain landscape background, active lifestyle, determined expression, wanderlust spirit, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, beach portrait, ocean waves background, salt-kissed hair, natural sun-kissed glow, carefree summer vibes, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, rooftop portrait, city skyline at dusk, urban sophistication, confident gaze, modern metropolitan aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, garden portrait, blooming flowers background, spring freshness, soft romantic lighting, feminine grace, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, coffee shop portrait, cozy cafe ambiance, warm ambient lighting, casual chic outfit, relaxed weekend vibe, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, library portrait, bookshelf background, intellectual atmosphere, thoughtful expression, academic aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, concert venue portrait, stage lighting, dynamic colorful illumination, energetic vibe, music festival atmosphere, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, minimalist portrait, solid color background, clean simple composition, focus on facial features, modern minimalist aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, industrial portrait, warehouse setting, raw urban backdrop, edgy attitude, contemporary street style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, luxury hotel portrait, elegant interior, sophisticated ambiance, upscale lifestyle, premium aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, yoga studio portrait, meditation pose, peaceful serene expression, natural light, wellness lifestyle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, artist studio portrait, paint splatters, creative chaos, artistic temperament, bohemian aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, night portrait, city lights bokeh, urban nightlife, glamorous evening look, cocktail attire, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, winter portrait, snowflake background, cold weather aesthetic, warm coat scarf, cozy winter vibes, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, autumn portrait, fall foliage background, warm earth tones, sweater weather, cozy seasonal aesthetic, {REALISM_BOOSTERS}",
    ],
    
    "lifestyle": [
        f"{LUNA_BASE}, sitting in cozy Parisian cafe, drinking espresso, casual chic outfit, warm ambient lighting, relaxed weekend vibe, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, walking on Mediterranean beach at sunset, flowing summer dress, ocean waves, golden hour lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, working from modern minimalist apartment, laptop on desk, natural daylight, focused productive mood, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, yoga session at sunrise, mountain viewpoint, athletic wear, meditation pose, peaceful serene expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cooking in modern kitchen, preparing healthy meal, fresh ingredients, smiling at camera, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, shopping in boutique, holding shopping bags, fashionable outfit, happy expression, retail therapy day, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, reading in park, sitting on blanket, sunny afternoon, casual weekend outfit, peaceful relaxation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cycling through city streets, athletic gear, urban exploration, active lifestyle, determined expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, farmers market visit, holding fresh produce basket, casual Sunday morning, community engagement, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, brunch with friends, restaurant table, laughing genuinely, social connection, mimosas, weekend vibes, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hiking mountain trail, athletic outdoor gear, breathtaking valley viewpoint, adventurous spirit, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, attending art gallery opening, cultured sophisticated look, wine glass, appreciating artwork, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, dog park visit, playing with friendly dog, joyful expression, casual weekend attire, animal lover, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, rooftop garden tending, watering plants, urban gardening hobby, green thumb, peaceful activity, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, photography walk, holding camera, capturing street scenes, artistic eye, creative pursuit, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, pottery class, hands covered in clay, focused concentration, creative expression, artistic endeavor, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, wine tasting, vineyard setting, sampling wines, sophisticated palate, leisure activity, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, beach volleyball game, athletic movement, competitive spirit, team sport, summer fun, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, museum visit, contemplating exhibits, cultural enrichment, thoughtful expression, educational outing, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, food truck festival, sampling street food, casual fun, diverse cuisine, outdoor event, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, kayaking on calm lake, water sport activity, nature immersion, peaceful paddling, outdoor adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, attending live music concert, crowd energy, enjoying performance, musical appreciation, nightlife, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, home workout session, yoga mat, exercise routine, fitness dedication, health-conscious lifestyle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, baking cookies in kitchen, apron on, flour on hands, homey comfort activity, domestic bliss, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, journaling at cafe, writing thoughts, reflective mood, coffee beside, introspective activity, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, attending comedy show, laughing heartily, entertained, enjoying performance, social outing, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, rock climbing at gym, athletic challenge, determination, physical strength, adventure sport, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, visiting botanical gardens, surrounded by flowers, nature appreciation, peaceful stroll, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, attending tech conference, networking, professional engagement, industry event, career development, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sunset picnic, blanket on grass, wine and cheese, romantic setting, golden hour, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, ice skating rink, winter activity, graceful movement, seasonal fun, cold weather sport, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, attending fashion show, front row seat, stylish outfit, industry event, trendsetting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, volunteer work, community service, helping others, compassionate action, giving back, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, stargazing night, telescope, clear sky, wonder and awe, cosmic perspective, {REALISM_BOOSTERS}",
    ],
    
    "modeling": [
        f"{LUNA_BASE}, high fashion photoshoot, designer haute couture gown, professional studio lighting, dramatic pose, vogue magazine style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, swimsuit modeling on luxury yacht, Mediterranean sea background, bikini, sun-kissed skin, confident pose, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lingerie fashion shoot, boudoir setting, silk sheets, soft romantic lighting, sensual but tasteful, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, street style fashion, urban Tokyo backdrop, trendy layered outfit, edgy confident attitude, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, fitness modeling, gym workout scene, leggings sports bra, flexing muscles, determined powerful expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, runway model walk, fashion week catwalk, spotlight, confident stride, designer collection, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, editorial spread, multi-pose sequence, fashion magazine layout, varied expressions, professional modeling, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, swimwear campaign, tropical beach location, turquoise water, vacation aesthetic, resort wear, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, athletic apparel modeling, sportswear brand campaign, dynamic action shot, movement, energy, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, luxury jewelry campaign, diamond necklace, elegant evening gown, sophisticated glamour, high-end advertising, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, denim jeans campaign, casual cool aesthetic, urban background, relatable everyday style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, evening wear modeling, red carpet gown, awards ceremony aesthetic, Hollywood glamour, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, activewear catalog, yoga poses, flexibility demonstration, wellness lifestyle, health brand, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, handbag campaign, luxury leather accessory, sophisticated carry, fashion-forward styling, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sunglasses modeling, summer campaign, poolside setting, cool confident attitude, eyewear brand, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, winter fashion coat modeling, wool overcoat, urban winter setting, sophisticated cold weather style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bridal modeling, wedding dress, romantic ethereal look, bride-to-be aesthetic, matrimonial elegance, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, footwear campaign, designer heels, leg-focused composition, shoe advertising, fashion accessory, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, watch campaign, luxury timepiece, wrist close-up, precision elegance, high-end accessory, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, perfume fragrance campaign, sensual alluring pose, bottle placement, olfactory advertising, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, plus-size fashion modeling, body positivity, curve celebration, inclusive fashion, empowering message, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, vintage-inspired modeling, retro 1950s aesthetic, pin-up styling, nostalgic fashion throwback, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, avant-garde fashion, experimental design, artistic interpretation, boundary-pushing style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sustainable fashion modeling, eco-friendly clothing, natural materials, ethical fashion statement, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, streetwear modeling, urban hip-hop aesthetic, sneaker culture, contemporary youth fashion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bohemian chic modeling, flowy fabrics, free-spirited aesthetic, festival fashion, nomadic style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, minimalist fashion modeling, clean lines, neutral palette, less-is-more aesthetic, modern simplicity, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, maximalist fashion modeling, bold patterns, vibrant colors, more-is-more aesthetic, statement pieces, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, gender-fluid fashion modeling, non-binary styling, progressive fashion, inclusive representation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, mature modeling, silver hair confidence, age-positive messaging, timeless elegance, wisdom beauty, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, tattoo modeling, body art showcase, alternative fashion, edgy self-expression, ink culture, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cosplay modeling, character costume, convention setting, fan culture, creative transformation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, maternity modeling, pregnant glow, expecting mother beauty, nurturing feminine energy, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, androgynous modeling, gender-neutral styling, fluid fashion expression, progressive representation, {REALISM_BOOSTERS}",
    ],
    
    "tech_business": [
        f"{LUNA_BASE}, tech conference keynote speaker, stage with spotlight, professional presentation, thought leader presence, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, startup office environment, whiteboard with ideas, casual business attire, innovative creative workspace, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, podcast recording studio, professional microphone, headphones, engaged conversation, content creator setup, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, coding session late night, multiple monitors, dark mode IDE, focused developer flow state, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, business meeting boardroom, presenting to executives, confident body language, leadership role, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, TED talk presentation, iconic red circle stage, inspiring audience, powerful public speaking, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, video call remote work, laptop screen, professional home office, work-from-home setup, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, networking event cocktail party, business cards exchange, professional connections, industry mixer, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, product launch event, unveiling new technology, media attention, innovation showcase, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, data analysis session, charts graphs screens, analytical thinking, business intelligence, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, investor pitch meeting, venture capitalists audience, funding proposal, entrepreneurial hustle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, team collaboration session, brainstorming with colleagues, creative problem-solving, teamwork, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, trade show booth, demonstrating product, engaging attendees, industry exhibition, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, executive portrait corner office, city skyline view, C-suite leadership, corporate success, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, webinar hosting, online teaching, educational content delivery, digital learning platform, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hackathon participation, intense coding competition, team collaboration, innovation sprint, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, magazine interview feature, journalist interviewer, thought leadership article, industry expert, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, award ceremony acceptance, holding trophy, recognition achievement, industry accolade, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, co-working space, shared office environment, freelancer community, collaborative atmosphere, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, blockchain cryptocurrency trading, multiple screens charts, financial technology, crypto investor, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, AI research lab, machine learning models, cutting-edge technology, scientific innovation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sustainable business meeting, ESG discussion, corporate responsibility, green initiatives, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, e-commerce fulfillment center, logistics operations, online business scaling, entrepreneurship, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, social media content creation, filming reels tiktoks, influencer marketing, digital presence, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, consulting client session, advisory meeting, strategic planning, business optimization, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, manufacturing facility tour, production floor, quality control, industrial operations, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, real estate property showing, luxury listing, client presentation, property investment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, healthcare telemedicine consultation, virtual patient care, medical technology, digital health, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, fintech app demonstration, mobile banking interface, financial innovation, payment solutions, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, education online course creation, lecture recording, knowledge sharing, e-learning platform, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hospitality hotel management, guest services excellence, tourism industry, customer experience, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, entertainment production set, film TV behind-scenes, creative industry, media production, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, nonprofit organization leadership, social impact mission, community development, charitable work, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, global summit attendance, international delegates, diplomatic engagement, worldwide collaboration, {REALISM_BOOSTERS}",
    ],
    
    "romantic_intimate": [
        f"{LUNA_BASE}, candlelit dinner for two, wine glasses, intimate restaurant setting, romantic atmosphere, soft warm lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bedroom morning selfie, silk pajamas, tousled bedhead hair, natural no-makeup look, soft window light, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bubble bath relaxation, rose petals, candles surrounding, spa self-care ritual, luxurious pampering, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lace lingerie on velvet chaise lounge, boudoir photography, dramatic shadows, seductive confident pose, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, romantic balcony view at night, city lights background, elegant cocktail dress, wine in hand, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, couples massage spa setting, relaxation tranquility, wellness retreat, peaceful serene atmosphere, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, fireplace cozy evening, warm glow, knit blanket, hot cocoa, hygge comfort aesthetic, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sunrise yoga partner stretch, mindful movement, wellness journey, balanced lifestyle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, handwritten love letter writing, sentimental moment, emotional vulnerability, romantic gesture, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, slow dancing living room, music playing, intimate connection, tender moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, picnic under stars, blanket constellation viewing, romantic night sky, magical evening, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cooking together kitchen, playful flour fight, fun domestic moment, relationship joy, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, beach walk hand-in-hand, sunset horizon, romantic seaside stroll, couple goals, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, anniversary celebration dinner, special occasion dressing up, milestone commemoration, lasting love, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lazy Sunday morning bed, breakfast in tray, relaxed intimacy, weekend indulgence, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, rain dance spontaneous joy, playful wet hair, carefree moment, embracing nature, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, stargazing telescope night, cosmic wonder shared, deep conversation, infinite possibilities, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, forest hike waterfall destination, adventure together, natural beauty, shared discovery, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, wine cellar tasting date, sophisticated ambiance, curated selection, refined palate, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, art class painting together, creative expression side-by-side, artistic connection, shared passion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, rooftop champagne toast, celebration moment, bubbly glasses clinking, achievement joy, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, snowball fight winter fun, playful laughter, cold weather romance, warm hearts, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, jazz club intimate seating, live music ambiance, sophisticated date night, smooth melodies, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, flower market selecting blooms, fragrant freshness, colorful variety, natural beauty appreciation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sailing sunset cruise, ocean breeze, nautical romance, horizon gazing, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, chocolate tasting indulgence, rich flavors, sensory pleasure, guilty delight, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, horseback beach ride, coastal trail, adventurous spirit, freedom feeling, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, opera night elegant attire, cultural sophistication, dramatic performance, artistic appreciation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hot air balloon ride, aerial adventure, breathtaking views, bucket list experience, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, private chef dining experience, gourmet cuisine, culinary artistry, luxury indulgence, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, midnight swim moonlight, water reflection, magical atmosphere, enchanting moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, antique shop treasure hunting, vintage finds, nostalgic exploration, shared discoveries, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, helicopter tour scenic flight, aerial perspective, thrilling experience, adventure luxury, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, couples therapy session, emotional growth work, relationship investment, communication building, {REALISM_BOOSTERS}",
    ],
    
    "travel_adventure": [
        f"{LUNA_BASE}, exploring ancient Rome Colosseum, tourist sightseeing, summer sundress, camera in hand, wanderlust adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hiking mountain trail, athletic outdoor gear, breathtaking valley viewpoint, active adventurous lifestyle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Santorini Greece vacation, iconic blue domes background, white dress, Mediterranean sea view, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, desert safari Dubai, luxury 4x4 vehicle, Arabian desert dunes, adventurous excursion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Northern Lights Iceland, aurora borealis night sky, winter coat hat, magical celestial phenomenon, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Tokyo street exploration, neon signs Shibuya crossing, urban Japan adventure, cultural immersion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Bali temple visit, traditional sarong, spiritual journey, Southeast Asian culture, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Swiss Alps skiing, powder snow slopes, winter sports action, mountain adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Machu Picchu Peru trek, ancient ruins backdrop, hiking achievement, South American expedition, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Safari Kenya wildlife viewing, jeep expedition, lion elephant spotting, African adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Venice gondola ride, canal scenery, romantic Italy travel, historic architecture, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Great Wall China hiking, historic landmark, Asian cultural experience, monumental scale, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Maldives overwater bungalow, turquoise lagoon, tropical paradise, luxury island getaway, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Patagonia glacier trekking, ice formations, extreme adventure, South American wilderness, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Egyptian pyramids Giza, ancient wonders, desert landscape, historical exploration, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Norwegian fjords cruising, dramatic cliffs, Scandinavian beauty, maritime adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Angkor Wat Cambodia sunrise, temple complex, spiritual awakening, Southeast Asian heritage, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Amazon rainforest expedition, jungle trekking, biodiversity hotspot, ecological adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Barcelona Gaudi architecture, Sagrada Familia backdrop, Spanish culture, artistic exploration, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, New Zealand bungee jumping, adrenaline rush, extreme sport, adventure capital, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Moroccan medina marketplace, colorful spices, North African culture, sensory overload, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Hawaiian volcano national park, lava landscapes, Pacific islands, geological wonder, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Scottish Highlands road trip, rolling green hills, castle ruins, Celtic heritage, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Vietnamese Ha Long Bay cruise, limestone karsts, emerald waters, UNESCO site, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Croatian Dubrovnik old town, medieval walls, Adriatic coast, Game of Thrones filming, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Tanzanian Zanzibar beaches, white sand turquoise water, Indian Ocean, island paradise, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Canadian Rockies camping, pristine lakes, wilderness experience, outdoor adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Istanbul Turkey bazaar, spice market, crossroads Europe Asia, cultural fusion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Australian Great Barrier Reef snorkeling, coral gardens, marine life, underwater wonder, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Portuguese Algarve coastline, dramatic cliffs, Atlantic beaches, European getaway, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Nepalese Everest base camp trek, Himalayan peaks, high altitude adventure, mountaineering pilgrimage, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Mexican cenote swimming, underground caves, Yucatan peninsula, natural pool adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Russian Red Square Moscow, St Basils Cathedral, Eastern European culture, historic landmark, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Fijian village homestay, indigenous culture, Pacific traditions, authentic local experience, {REALISM_BOOSTERS}",
    ],
}

total_prompts = sum(len(p) for p in PROMPTS.values())
print(f"\n📊 LOADED {total_prompts} PROMPTS ACROSS {len(PROMPTS)} CATEGORIES:")
for category, prompts in PROMPTS.items():
    print(f"   • {category:20} {len(prompts):3} images")
print(f"\n🎯 TARGET: ~200 images total")
print(f"   Current count: {total_prompts}")
if total_prompts < 200:
    print(f"   ⚠️  Need {200 - total_prompts} more prompts to reach 200")
    print(f"   ℹ️  Will generate multiple variations per prompt")

# ============================================================================
# CELL 4: GENERATE ALL IMAGES
# ============================================================================
print("\n🚀 CELL 4: STARTING MASS GENERATION")
print("=" * 80)
print(f"\n⏳ Generating {total_prompts} images with Z-Image-Turbo...")
print(f"   Model: {MODEL_ID}")
print(f"   Guidance: {GUIDANCE_SCALE}")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Memory strategy: Sequential CPU offload")
print(f"\n⏱️  ESTIMATED TIME:")
print(f"   ~45-60 seconds per image")
print(f"   Total: ~{(total_prompts * 50) / 60:.0f}-{(total_prompts * 60) / 60:.0f} minutes ({(total_prompts * 55) / 3600:.1f} hours)")
print(f"\n💡 TIP: This will take 2.5-3.5 hours.")
print(f"   Keep your browser tab active.")
print(f"   Download immediately when complete!\n")

generated_count = 0
failed_count = 0
stats = {}

for category, prompts in PROMPTS.items():
    cat_dir = f"{OUTPUT_DIR}/{category}"
    os.makedirs(cat_dir, exist_ok=True)
    
    print(f"\n{'='*70}")
    print(f"📸 GENERATING {category.upper()} ({len(prompts)} prompts)")
    print(f"{'='*70}")
    
    category_count = 0
    
    for i, prompt in enumerate(prompts):
        try:
            seed = SEED_BASE + generated_count
            generator = torch.Generator("cuda").manual_seed(seed)
            
            print(f"\n   [{generated_count + 1}/{total_prompts}] {prompt[:70]}...")
            
            image = pipe(
                prompt=prompt,
                height=RESOLUTION,
                width=RESOLUTION,
                num_inference_steps=NUM_INFERENCE_STEPS,
                guidance_scale=GUIDANCE_SCALE,
                generator=generator
            ).images[0]
            
            filename = f"{cat_dir}/luna_{category}_{i+1:03d}_s{seed}.png"
            image.save(filename, "PNG")
            
            generated_count += 1
            category_count += 1
            print(f"      ✅ #{generated_count} saved (seed: {seed})")
            
        except Exception as e:
            failed_count += 1
            print(f"      ❌ ERROR: {e}")
            continue
    
    stats[category] = category_count
    print(f"\n   ✅ Completed {category}: {category_count}/{len(prompts)} images")

print(f"\n{'='*80}")
print(f"🎉 MASS GENERATION COMPLETE!")
print(f"{'='*80}")
print(f"\n📊 FINAL SUMMARY:")
for category, count in stats.items():
    print(f"   {category:20} {count:3} images")
print(f"\n   TOTAL GENERATED: {generated_count}")
print(f"   FAILED: {failed_count}")
print(f"   SUCCESS RATE: {(generated_count / (generated_count + failed_count) * 100):.1f}%")
print(f"\n💾 LOCATION: {OUTPUT_DIR}/")

# ============================================================================
# CELL 5: CREATE DOWNLOAD PACKAGE
# ============================================================================
print("\n📦 CELL 5: CREATING DOWNLOAD PACKAGE")
print("=" * 80)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
zip_name = f"luna_vega_production_200_{timestamp}.zip"
zip_path = f"/kaggle/working/{zip_name}"

print(f"\n⏳ Creating ZIP archive...")
print(f"   This may take 2-3 minutes for {generated_count} images...")

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
    for root, dirs, files_list in os.walk(OUTPUT_DIR):
        for file in files_list:
            if file.endswith('.png'):
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, OUTPUT_DIR)
                zipf.write(file_path, arcname)

file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"\n✅ ZIP created successfully!")
print(f"   File: {zip_path}")
print(f"   Size: {file_size_mb:.1f} MB")
print(f"   Contains: {generated_count} images organized by category")

print(f"\n🚀 CLICK THE LINK BELOW TO DOWNLOAD:")
display(FileLink(zip_name))

print(f"\n💾 EXTRACTION INSTRUCTIONS:")
print(f"   1. Download the ZIP file")
print(f"   2. Extract to: /home/medy/Documents/apos-agent/content/")
print(f"   3. Images will be organized in subfolders by category")
print(f"\n🎉 LUNA VEGA PRODUCTION LIBRARY READY!")
print(f"   Total images: {generated_count}")
print(f"   Ready to dominate all platforms!")
print(f"\n📱 NEXT STEPS:")
print(f"   1. Review and select profile pictures")
print(f"   2. Complete platform bios")
print(f"   3. Set up link-in-bio")
print(f"   4. LAUNCH across Instagram, TikTok, Twitter, LinkedIn, OnlyFans, Fanvue!")
print("=" * 80)

# Cleanup offload folder to free space
import shutil
if os.path.exists(OFFLOAD_DIR):
    print(f"\n🧹 Cleaning up offload folder...")
    shutil.rmtree(OFFLOAD_DIR)
    print(f"   ✅ Offload folder removed")

print(f"\n💜 LUNA VEGA IS READY TO LAUNCH! 🚀")
print("=" * 80)
