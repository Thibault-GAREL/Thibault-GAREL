"""Generate dark-mode SVG cards (titre + description) for each project.

Output: `badges/cards/<name>.svg`. Run `generate_light_cards.py` afterwards to derive
light variants, and `add_shadows.py` to apply drop shadows.

Style note: committed SVGs use `fill="#ffffff"` for the label and `font-size="12"` for
description (see CLAUDE.md §"Bugs et désynchronisations connus"). This script matches
that style; do NOT revert without updating all existing cards.
"""
import os

from categories import CATEGORIES as CATS

os.makedirs('badges/cards', exist_ok=True)

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
EFONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI Emoji', 'Segoe UI', sans-serif"
BG = "#0d1117"
WHITE = "#f0f6fc"
GREY = "#8b949e"
W = 200

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def wrap(text, max_chars):
    lines, cur = [], ''
    for word in text.split():
        if len(cur) + len(word) + (1 if cur else 0) <= max_chars:
            cur += (' ' if cur else '') + word
        else:
            if cur: lines.append(cur)
            cur = word
    if cur: lines.append(cur)
    return lines

def svg(cat_key, title, desc, link_labels, members=None, min_h=140, width=W):
    """One card. `width` is the width it will be displayed at, so the text keeps
    the same physical size everywhere: group cards are shown at 400 in the README,
    so they are generated at 400 rather than blown up from 200."""
    color, label = CATS[cat_key][1], CATS[cat_key][0]
    # the wrap limits are tuned for 200, they scale with the width
    title_lines = wrap(title, round(21 * width / W))
    desc_lines  = wrap(desc,  round(29 * width / W))

    # Calcul hauteur
    h = 14 + 4 + len(title_lines)*16 + 6 + len(desc_lines)*13 + 10
    if members:
        # the "Team :" line (13) + one line per member (12) + the gap before the links (10)
        h += 13 + len(members) * 12 + 10
    h += len(link_labels) * 14 + 14
    h = max(min_h, h)

    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}">')
    out.append(f'  <rect width="{width}" height="{h}" rx="12" fill="{BG}"/>')
    out.append(f'  <rect width="{width}" height="{h}" rx="12" fill="none" stroke="{color}" stroke-width="1" opacity="0.35"/>')
    out.append(f'  <rect width="4" height="{h}" rx="2" fill="{color}"/>')

    y = 22
    # The emoji variation selector (U+FE0F, as in '🖼️') is invisible, so it takes no width.
    bw = min(len(label.replace('️', '')) * 6 + 14, width - 20)
    out.append(f'  <rect x="14" y="{y-13}" width="{bw}" height="15" rx="7" fill="{color}" opacity="0.2"/>')
    # Label rendered in white over the tinted badge background (matches committed SVGs).
    out.append(f'  <text x="20" y="{y}" font-family="{EFONT}" font-size="9" fill="#ffffff">{esc(label)}</text>')

    y += 18
    for tl in title_lines:
        out.append(f'  <text x="14" y="{y}" font-family="{FONT}" font-size="13" font-weight="700" fill="{WHITE}">{esc(tl)}</text>')
        y += 16

    y += 6
    for dl in desc_lines:
        # Description at font-size 12 (committed style); the wrap() limit of 29 chars is tuned for this.
        out.append(f'  <text x="14" y="{y}" font-family="{FONT}" font-size="12" fill="{GREY}">{esc(dl)}</text>')
        y += 13

    if members:
        y += 10
        out.append(f'  <text x="14" y="{y}" font-family="{FONT}" font-size="9" font-weight="600" fill="{color}" opacity="0.9">Team :</text>')
        y += 13
        for m in members:
            out.append(f'  <text x="14" y="{y}" font-family="{FONT}" font-size="9" fill="{GREY}">{esc(m)}</text>')
            y += 12

    y += 10
    for lbl in link_labels:
        out.append(f'  <text x="14" y="{y}" font-family="{FONT}" font-size="10" fill="{color}">→ {esc(lbl)}</text>')
        y += 14

    out.append('</svg>')
    return '\n'.join(out)

def GROUP_CARD(cat_key, title, desc):
    """A group project card: 400 wide (its display width), 140 high like its logo."""
    return svg(cat_key, title, desc, [], None, min_h=140, width=400)


GH = 'https://github.com/Thibault-GAREL/'

projects = [
    # (filename, cat, title, desc, [link_labels], members)
    # Research paper: the three cards of the OPENER section, then the two Law-OPENER ones.
    # Their logo tiles are not plain images, so they are built by
    # make_research_thumbs.py, which reads these very entries to stay the single
    # source of truth.
    ('research_opener_paper', 'research', 'OPENER Paper',  'Open NER from pre-trained bricks. 40.1 AMI e2e, 39.5 zero-shot.',        ['Google Scholar'], None),
    ('research_opener_model', 'research', 'OPENER Models', 'opener-zs and opener-sup, ready to use from the HF Hub.',                ['Hugging Face'],   None),
    ('research_opener_code',  'research', 'OPENER Code',   'Full pipeline and the 13-dataset benchmark on quality, latency, energy.', ['GitHub'],        None),
    ('research_law_opener_paper', 'research', 'Law-OPENER Paper', 'NLLP 2026 @ EMNLP. Legal NER, no retraining. 35.9 AMI e2e, 61.4 on gold.',      ['ACL Anthology'], None),
    ('research_law_opener_code',  'research', 'Law-OPENER Code',  'Full pipeline and the legal benchmark (EN, PT, DE) on quality, latency, energy.', ['GitHub'],         None),

    ('lm_original_llm',      'lm',       'Original LLM',                  'Bigram & Transformer language models built from scratch (GPT-style).',            ['GitHub'],  None),
    ('lm_modern_llm',        'lm',       'Modern LLM',                    'GPT-style LLM trained with every modern upgrade since Attention Is All You Need.',['GitHub'],  None),
    ('lm_j_space',           'lm',       'J-space',                       'The J-space explained, and a J-lens that reads the thoughts of Qwen 3.5.',        ['GitHub'],  None),
    ('lm_rag',               'lm',       'RAG - PDF Chatbot',             'Chatbot that reads and answers questions from any PDF using RAG.',                ['GitHub'],  None),
    ('lm_clip',              'lm',       'CLIP Embedding Tools',          'Opposite embedding finder and arithmetic operations using CLIP.',                  ['GitHub'],  None),
    ('lm_robot_local_llm',   'lm',       'Robot Controlled by Local LLM', 'Two-wheel robot driven by a local Mistral turning plain sentences into motor commands.', ['GitHub'], None),

    ('vision_gan',           'vision',   'Image Generator GAN',           'Generate realistic images using a GAN trained from scratch.',                    ['GitHub'],  None),
    ('vision_finetune_sd',   'vision',   'SD 1.5 LoRA Fine-tune',         'Fine-tuned SD 1.5 with LoRA on 15 chibi self-portraits. Trained on RunPod for <1€.', ['GitHub'],  None),

    ('wm_from_scratch',      'wm',       'World Models',                  'Guide to world models and JEPA. Model training coming soon.',                    ['GitHub'],  None),
    ('wm_snake',             'wm',       'Snake AI - World Model',        'JEPA world model built from scratch. Plans in latent space, no learned policy.',  ['GitHub'],  None),

    ('neural_scratch',      'neural',   'Neural Networks from Scratch',  'Full neural network library built from scratch in C and Excel.',                  ['GitHub'],  None),
    ('neural_asr',           'neural',   'Automatic Speech Recognition',  'School project, ASR system built from scratch.',                                 ['GitHub'],  None),

    ('rl_snake_dt',          'rl_dt',    'Snake AI - Decision Tree',      'Snake agent using a decision tree to choose its next move.',                      ['GitHub'],  None),
    ('rl_snake_ga',          'rl_ga',    'Snake AI - Genetic Algorithm',  'Snake agent evolved through generations with a genetic algorithm.',               ['GitHub'],  None),
    ('rl_driving_ga',        'rl_ga',    'Driving AI - Genetic Algorithm','Self-driving car trained with a genetic algorithm.',                              ['GitHub'],  None),
    ('rl_walking_ga',        'rl_ga',    'Walking AI - Genetic Algorithm','AI learning to walk using Box2D physics engine and genetic algorithm.',           ['GitHub'],  None),
    ('rl_q_learning',        'rl_ql',    'Q-Learning',                    'Agent finding the optimal path in a grid world using Q-Learning.',                ['GitHub'],  None),
    ('rl_snake_dql',         'rl_ql',    'Snake AI - Deep Q-Learning',    'Snake agent trained with a Deep Q-Network (DQN).',                               ['GitHub'],  None),
    ('rl_driving_dql',       'rl_ql',    'Driving AI - Deep Q-Learning',  'Self-driving car trained with a Deep Q-Network (DQN).',                          ['GitHub'],  None),
    ('rl_snake_ppo',         'rl_ppo',   'Snake AI - PPO',                'Snake agent trained with Proximal Policy Optimization.',                          ['GitHub'],  None),
    ('rl_sc2',               'rl_ppo',   'StarCraft 2 AI - PPO + VLM',   'SC2 AI combining Vision-Language Model with PPO reinforcement learning.',         ['GitHub'],  None),
    ('rl_unity_move',        'rl_unity', 'Unity AI - Move',               'Unity agent learning to move towards a target using ML-Agents.',                  ['GitHub'],  None),
    ('rl_unity_greedy',      'rl_unity', 'Unity AI - Greedy',             'Unity agent learning to collect rewards greedily using ML-Agents.',               ['GitHub'],  None),
    ('rl_unity_drive',       'rl_unity', 'Unity AI - Drive',              'Unity agent learning to drive through a maze using ML-Agents.',                   ['GitHub'],  None),


    ('game_snake',           'games',    'Snake Game',                    'Classic Snake game built in Python with Pygame.',                                 ['GitHub'],  None),
    ('game_driving',         'games',    'Driving Game',                  'Top-down driving game built as training environment for RL agents.',               ['GitHub'],  None),
    ('game_sandbox',         'games',    'Human Sandbox',                 'Natural selection simulation engine with evolving agents.',                        ['GitHub'],  None),
    ('game_starwars',        'games',    'Star Wars Park (C)',             'School project, Star Wars themed park with mini-games in C.',                    ['GitHub'],  None),
    ('game_maze',            'games',    'Asterix & Obelix Maze (C)',     'School project, Maze game featuring Asterix & Obelix in C.',                     ['GitHub'],  None),

    ('physics_gravity',      'physics',  'Gravity Simulation 2D',         '2D gravity simulation with multiple bodies interacting.',                         ['GitHub'],  None),
    ('physics_attraction',   'physics',  'Attraction / Repulsion',         'Particle simulation with attraction and repulsion forces.',                       ['GitHub'],  None),
    ('physics_muscular',     'physics',  '2D Muscular Simulation',         '2D simulation of muscles and tendons with a physics engine.',                    ['GitHub'],  None),
    ('physics_general_relativity', 'physics', 'Gravity & Relativity',         'Newton vs General Relativity (Schwarzschild): Mercury precession, light deflection.', ['GitHub'],  None),

    ('n8n_whatsapp',         'n8n',      'WhatsApp AI Assistant',         'Local LLM accessible via WhatsApp using n8n automation.',                         ['GitHub'],  None),
    ('n8n_mail',             'n8n',      'Smart Mail Labeling',           'Automatic and intelligent mail sorting with AI labeling via n8n.',                 ['GitHub'],  None),

    ('data_iss',             'data',     'ISS Real-Time Analysis',        'School project, Real-time ISS data analysis with Apache Spark.',                  ['GitHub'],  None),
]

group_projects = [
    ('group_cnd', 'group', 'Hackathon with the CND',
     'AI detecting cyberattacks against the French army. Ranked 3rd out of 11 engineering schools in phase 1, then 1st at the final, winner of the hackathon.',
     ['Frontend', 'Backend', 'Phase 2 - Cyberattack Detection'],
     ['T. Garel · A. de Vulpian · A. Brons', 'R. Querieaux · Z. Amzil']),

    ('group_ppe', 'group', 'PPE - Smart Contract LLM',
     'LLM benchmarking & LoRA fine-tuning of TinyLlama on Solidity smart contracts.',
     ['LLM Test', 'LoRA Fine-tune', 'Graphs'],
     ['T. Garel · A. Brons · V. Kocijancic', 'H. Riviere · A. Goudedranche · O. El Alami']),

    ('group_resilient', 'group', 'Resilient AI Challenge',
     'Compressing Gemma 4 to make it more efficient and resilient.',
     ['Tests', 'Dataset & Benchmark'],
     ['T. Garel · A. Brons · M. Lacombe', 'J. Houngbadji · D. Sow Achta · D. Laouedj', '⭐ B. P. Bhuyan (researcher)']),
]

# Selected Work, the highlights shown before every other project in the README.
# Only the cards that differ from an existing one live here: the Law-OPENER
# paper, the Original LLM and the neural networks in C reuse their own card.
# Built with their shadow and light variant by make_highlights.py, not by the
# __main__ below.
highlight_cards = [
    # (filename, cat, title, desc, [link_labels])
    # The journal paper is not out yet, so its tile leads to the code for now.
    ('highlight_opener', 'research', 'OPENER Paper',
     'Open NER from pre-trained bricks. 40.1 AMI e2e, 39.5 zero-shot.', ['GitHub']),
    ('highlight_cnd', 'group', 'CND Hackathon',
     '1st place. AI detecting cyberattacks against the French army.', ['LinkedIn']),
    # The tile leads to the Reinforcement Learning block of the portfolio.
    ('highlight_rl', 'rl', 'RL Algorithms Compared',
     'Genetic, DQL, PPO and more, on Snake, driving and 3D Unity agents.', ['All RL projects']),
]

if __name__ == '__main__':
    for fname, cat, title, desc, links, members in projects:
        content = svg(cat, title, desc, links, members, min_h=140)
        with open(f'badges/cards/{fname}.svg', 'w', encoding='utf-8') as f:
            f.write(content)

    for fname, cat, title, desc, links, members in group_projects:
        # The card itself carries only the label, the title and the description:
        # the team and the links are shields.io badges placed under it in the
        # README (see update_readme_cards.GROUP_BLOCKS). It is generated at its
        # display width, 400, and kept at 140 high so it lines up with its logo.
        content = GROUP_CARD(cat, title, desc)
        with open(f'badges/cards/{fname}.svg', 'w', encoding='utf-8') as f:
            f.write(content)

    print(f'OK - {len(projects)} cartes projets + {len(group_projects)} cartes groupe générées')
