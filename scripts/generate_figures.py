import os
os.environ['MPLCONFIGDIR'] = '/tmp/matplotlib'
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs('figures', exist_ok=True)

# 1. SYSTEM ARCHITECTURE DIAGRAM
fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

# Title
ax.text(50, 96, "FoodLens AI: Three-Tier System Architecture", 
        ha='center', va='center', fontsize=14, fontweight='bold', family='sans-serif', color='#1e293b')

# TIER 1: Presentation Layer
p1 = patches.FancyBboxPatch((5, 10), 26, 80, boxstyle="round,pad=1.5", 
                            edgecolor="#0284c7", facecolor="#f0f9ff", linewidth=2)
ax.add_patch(p1)
ax.text(18, 86, "TIER 1: PRESENTATION LAYER", ha='center', va='center', 
        fontsize=10, fontweight='bold', color="#0369a1")
ax.text(18, 82, "(Client Web Interface)", ha='center', va='center', 
        fontsize=8.5, fontstyle='italic', color="#0284c7")

sub_boxes_t1 = [
    ("Responsive UI (HTML5 / Tailwind)", 68, "#e0f2fe"),
    ("Drag-and-Drop Image Uploader", 54, "#e0f2fe"),
    ("Client-side File Validation\n(Type & Size Checks <=15 MB)", 40, "#e0f2fe"),
    ("Interactive Results Display\n(Top-3 Confidence Bars & Nutrition)", 24, "#e0f2fe"),
]
for title, y, fc in sub_boxes_t1:
    b = patches.FancyBboxPatch((7, y-5), 22, 10, boxstyle="round,pad=0.8", 
                               edgecolor="#38bdf8", facecolor=fc, linewidth=1.2)
    ax.add_patch(b)
    ax.text(18, y, title, ha='center', va='center', fontsize=8, color="#0f172a")

# TIER 2: API & Routing Layer
p2 = patches.FancyBboxPatch((37, 10), 26, 80, boxstyle="round,pad=1.5", 
                            edgecolor="#0d9488", facecolor="#f0fdfa", linewidth=2)
ax.add_patch(p2)
ax.text(50, 86, "TIER 2: SERVICE LAYER", ha='center', va='center', 
        fontsize=10, fontweight='bold', color="#0f766e")
ax.text(50, 82, "(FastAPI Asynchronous Backend)", ha='center', va='center', 
        fontsize=8.5, fontstyle='italic', color="#0d9488")

sub_boxes_t2 = [
    ("FastAPI REST Endpoints\n(/health & /predict)", 68, "#ccfbf1"),
    ("CORS Security Middleware\n& Origin Whitelisting", 54, "#ccfbf1"),
    ("Pydantic Request / Response\nSchema Validation", 40, "#ccfbf1"),
    ("In-Memory PIL Stream Decoder\n(Zero Disk Latency)", 24, "#ccfbf1"),
]
for title, y, fc in sub_boxes_t2:
    b = patches.FancyBboxPatch((39, y-5), 22, 10, boxstyle="round,pad=0.8", 
                               edgecolor="#2dd4bf", facecolor=fc, linewidth=1.2)
    ax.add_patch(b)
    ax.text(50, y, title, ha='center', va='center', fontsize=8, color="#0f172a")

# TIER 3: Deep Learning Inference Layer
p3 = patches.FancyBboxPatch((69, 10), 26, 80, boxstyle="round,pad=1.5", 
                            edgecolor="#7c3aed", facecolor="#faf5ff", linewidth=2)
ax.add_patch(p3)
ax.text(82, 86, "TIER 3: INFERENCE LAYER", ha='center', va='center', 
        fontsize=10, fontweight='bold', color="#6d28d9")
ax.text(82, 82, "(TensorFlow / Keras MobileNetV2)", ha='center', va='center', 
        fontsize=8.5, fontstyle='italic', color="#7c3aed")

sub_boxes_t3 = [
    ("PreprocessInput Layer\n([0, 255] -> [-1, 1] Rescaling)", 68, "#f3e8ff"),
    ("Frozen MobileNetV2 Backbone\n(ImageNet Pretrained, 154 Layers)", 54, "#f3e8ff"),
    ("Global Avg Pooling & Dropout\n(1280-dim Features, Rate 0.3)", 40, "#f3e8ff"),
    ("30-Class Softmax Dense Head\n& Nutritional Knowledge Engine", 24, "#f3e8ff"),
]
for title, y, fc in sub_boxes_t3:
    b = patches.FancyBboxPatch((71, y-5), 22, 10, boxstyle="round,pad=0.8", 
                               edgecolor="#c084fc", facecolor=fc, linewidth=1.2)
    ax.add_patch(b)
    ax.text(82, y, title, ha='center', va='center', fontsize=8, color="#0f172a")

# Inter-tier communication arrows
# Tier 1 <-> Tier 2
ax.annotate('', xy=(37, 58), xytext=(31, 58),
            arrowprops=dict(arrowstyle="->", color="#0284c7", lw=2, mutation_scale=15))
ax.text(34, 61, "HTTP POST\n(Multipart File)", ha='center', va='bottom', fontsize=7, fontweight='bold', color="#0369a1")

ax.annotate('', xy=(31, 46), xytext=(37, 46),
            arrowprops=dict(arrowstyle="->", color="#0d9488", lw=2, mutation_scale=15))
ax.text(34, 43, "JSON Predictions\n& Confidence", ha='center', va='top', fontsize=7, fontweight='bold', color="#0f766e")

# Tier 2 <-> Tier 3
ax.annotate('', xy=(69, 58), xytext=(63, 58),
            arrowprops=dict(arrowstyle="->", color="#0d9488", lw=2, mutation_scale=15))
ax.text(66, 61, "Batch Tensor\n(1, 224, 224, 3)", ha='center', va='bottom', fontsize=7, fontweight='bold', color="#0f766e")

ax.annotate('', xy=(63, 46), xytext=(69, 46),
            arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=2, mutation_scale=15))
ax.text(66, 43, "Softmax Scores\n(30 Probabilities)", ha='center', va='top', fontsize=7, fontweight='bold', color="#6d28d9")

plt.tight_layout()
plt.savefig("figures/system_architecture.png", dpi=300, bbox_inches='tight')
plt.close()
print("Saved figures/system_architecture.png")


# 2. FOOD RECOGNITION WORKFLOW DIAGRAM
fig, ax = plt.subplots(figsize=(11, 4.2), dpi=300)
ax.set_xlim(0, 110)
ax.set_ylim(0, 50)
ax.axis('off')

# Title
ax.text(55, 46, "FoodLens AI: End-to-End Image Recognition Workflow", 
        ha='center', va='center', fontsize=13, fontweight='bold', color='#1e293b')

steps = [
    ("Step 1\nFood Image\nUpload", 10, "#e0f2fe", "#0284c7"),
    ("Step 2\nFormat & Size\nValidation", 25, "#ccfbf1", "#0d9488"),
    ("Step 3\nImage Resizing\n(224x224 RGB)", 40, "#fef3c7", "#d97706"),
    ("Step 4\nMobileNetV2\nFeature Extr.", 55, "#fee2e2", "#dc2626"),
    ("Step 5\nSoftmax\nClassification", 70, "#f3e8ff", "#7c3aed"),
    ("Step 6\nTop-3 Ranking\n& Threshold", 85, "#e0e7ff", "#4338ca"),
    ("Step 7\nNutritional\nProfile Card", 100, "#dcfce7", "#16a34a"),
]

for title, x, fc, ec in steps:
    b = patches.FancyBboxPatch((x-6, 12), 12, 22, boxstyle="round,pad=1.0",
                               edgecolor=ec, facecolor=fc, linewidth=1.8)
    ax.add_patch(b)
    ax.text(x, 23, title, ha='center', va='center', fontsize=8, fontweight='bold', color='#1e293b')

for i in range(len(steps)-1):
    x1 = steps[i][1] + 6
    x2 = steps[i+1][1] - 6
    ax.annotate('', xy=(x2, 23), xytext=(x1, 23),
                arrowprops=dict(arrowstyle="->", color="#64748b", lw=2, mutation_scale=14))

plt.tight_layout()
plt.savefig("figures/food_recognition_workflow.png", dpi=300, bbox_inches='tight')
plt.close()
print("Saved figures/food_recognition_workflow.png")


# 3. MOBILENETV2 ARCHITECTURE DIAGRAM
fig, ax = plt.subplots(figsize=(10, 4.8), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)
ax.axis('off')

# Title
ax.text(50, 56, "MobileNetV2 Transfer Learning Architecture with Frozen ImageNet Weights", 
        ha='center', va='center', fontsize=12, fontweight='bold', color='#1e293b')

layers = [
    ("Input Image\n(224x224x3 RGB)", 9, 20, 14, 24, "#f1f5f9", "#64748b"),
    ("Lambda Layer\n(preprocess_input\n[-1, 1] range)", 27, 20, 14, 24, "#e0f2fe", "#0284c7"),
    ("Frozen Backbone\n(MobileNetV2\n154 layers / inverted\nresiduals, 2.26M params)", 49, 18, 20, 28, "#fef3c7", "#d97706"),
    ("Global Avg Pool\n(reduces 7x7x1280\nto 1280 vector)", 71, 20, 13, 24, "#ccfbf1", "#0d9488"),
    ("Dropout (0.3) &\nDense Head\n(30 Food Classes,\nSoftmax, 38.4K params)", 89, 20, 14, 24, "#f3e8ff", "#7c3aed"),
]

for title, cx, cy, w, h, fc, ec in layers:
    b = patches.FancyBboxPatch((cx - w/2, cy - h/2), w, h, boxstyle="round,pad=1.0",
                               edgecolor=ec, facecolor=fc, linewidth=1.8)
    ax.add_patch(b)
    ax.text(cx, cy, title, ha='center', va='center', fontsize=7.5, fontweight='bold', color='#1e293b')

for i in range(len(layers)-1):
    x1 = layers[i][1] + layers[i][3]/2
    x2 = layers[i+1][1] - layers[i+1][3]/2
    ax.annotate('', xy=(x2, 20), xytext=(x1, 20),
                arrowprops=dict(arrowstyle="->", color="#475569", lw=2, mutation_scale=14))

# Annotation about frozen vs trainable
ax.text(49, 6, "Frozen ImageNet Weights (Non-Trainable: 2,257,984 parameters)", 
        ha='center', va='center', fontsize=8.5, fontstyle='italic', color="#b45309",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#fffbeb", edgecolor="#f59e0b", lw=1))
ax.text(89, 6, "Trainable Weights\n(38,430 params)", 
        ha='center', va='center', fontsize=8, fontstyle='italic', color="#6d28d9",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#faf5ff", edgecolor="#c084fc", lw=1))

plt.tight_layout()
plt.savefig("figures/mobilenetv2_architecture.png", dpi=300, bbox_inches='tight')
plt.close()
print("Saved figures/mobilenetv2_architecture.png")
