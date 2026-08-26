"""
Feature engineering module to extract quantitative and boolean signal features
from social media profile inputs. Handles division by zero and missing values safely.
"""

import re
from src.schemas import ProfileInput, FeatureVector
from src.utils import calculate_similarity, count_emojis, sanitize_text


# High-risk financial/scam contact keywords
CONTACT_TERMS = [
    "whatsapp", "telegram", "wa.me", "t.me", "dm for", "inbox me", "text me",
    "send crypto", "whatsapp me", "zelle", "cashapp", "paypal", "forex", "binary"
]

# Promotional and giveaway keywords
PROMOTIONAL_TERMS = [
    "giveaway", "free gift", "click link", "discount code", "promo", "affiliate",
    "winner", "claim now", "guaranteed profit", "investment", "double your money"
]

# Generic / Default Bio Patterns
GENERIC_BIO_PATTERNS = [
    "welcome to my page", "just living life", "no bio", "hello world",
    "official account", "dm for info", "living the dream"
]


def extract_features(profile: ProfileInput) -> FeatureVector:
    """
    Extract a comprehensive FeatureVector from raw ProfileInput.
    Guarantees non-negative denominators and safe float math.
    """
    # 1. Basic Metadata Features
    age = max(0, profile.account_age_days)
    followers = max(0, profile.followers)
    following = max(0, profile.following)
    posts = max(0, profile.post_count)
    posts_30 = max(0, profile.posts_last_30_days)

    # 2. Network Ratios (Safe Division with epsilon offset)
    eps = 1e-5
    follower_following_ratio = round(followers / (following + eps), 4)
    following_to_follower_ratio = round(following / (followers + eps), 4)

    # 3. Activity Features
    posting_freq_daily = round(posts_30 / 30.0, 4)

    # 4. Bio Text Analysis
    bio_clean = sanitize_text(profile.bio_text).lower()
    bio_len = len(bio_clean)
    
    bio_has_url = bool(re.search(r'https?://|t\.me|wa\.me|bit\.ly|linktr\.ee', bio_clean)) or profile.has_external_link
    bio_has_contact = any(term in bio_clean for term in CONTACT_TERMS)
    bio_has_promo = any(term in bio_clean for term in PROMOTIONAL_TERMS)
    bio_is_generic = (bio_len < 5) or any(pattern in bio_clean for pattern in GENERIC_BIO_PATTERNS)
    
    emoji_cnt = count_emojis(profile.bio_text)
    bio_has_excessive_emojis = emoji_cnt >= 6

    # 5. Username Structure Analysis
    username_clean = profile.username.strip()
    digit_cnt = sum(c.isdigit() for c in username_clean)
    username_len = max(1, len(username_clean))
    digit_ratio = round(digit_cnt / username_len, 4)
    username_has_many_digits = (digit_ratio >= 0.35) or (digit_cnt >= 4)

    # 6. Display Name vs Username Similarity
    display_clean = profile.display_name.strip() if profile.display_name else username_clean
    similarity = calculate_similarity(display_clean, username_clean)

    # 7. Image Verification Features
    image_reuse_lvl = profile.image_reuse_level.value
    unrelated_img_accounts = max(0, profile.unrelated_image_account_count)

    # 8. Data Completeness Score
    # Calculates percentage of optional/detailed fields filled by user
    completeness_signals = [
        bool(profile.profile_url),
        bool(profile.display_name),
        profile.account_age_days > 0,
        profile.followers > 0 or profile.following > 0,
        profile.post_count > 0,
        bool(profile.bio_text),
        profile.has_profile_picture
    ]
    completeness_score = round(sum(completeness_signals) / len(completeness_signals), 4)

    return FeatureVector(
        account_age_days=age,
        follower_count=followers,
        following_count=following,
        follower_following_ratio=follower_following_ratio,
        following_to_follower_ratio=following_to_follower_ratio,
        post_count=posts,
        posts_last_30_days=posts_30,
        posting_frequency_daily=posting_freq_daily,
        bio_length=bio_len,
        bio_has_url=bio_has_url,
        bio_has_contact_terms=bio_has_contact,
        bio_has_promotional_terms=bio_has_promo,
        bio_is_generic=bio_is_generic,
        bio_has_excessive_emojis=bio_has_excessive_emojis,
        username_digit_count=digit_cnt,
        username_digit_ratio=digit_ratio,
        username_has_many_digits=username_has_many_digits,
        display_name_username_similarity=round(similarity, 4),
        has_profile_picture=profile.has_profile_picture,
        image_reuse_level=image_reuse_lvl,
        unrelated_image_account_count=unrelated_img_accounts,
        is_verified=profile.is_verified,
        has_external_link=profile.has_external_link,
        data_completeness_score=completeness_score
    )
