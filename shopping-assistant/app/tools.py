# Mock registered users and valid single-use discount codes
REGISTERED_USERS = {"user-123", "user-456", "user-789", "customer-1"}
VALID_CODES = {"WELCOME50", "SUMMER20"}

# In-memory store for redeemed codes
REDEEMED_CODES: set[str] = set()


def redeem_discount_code(code: str, user_id: str) -> str:
    """Redeems a single-use discount code for a registered user.

    Args:
        code: The discount code to redeem (e.g. WELCOME50, SUMMER20).
        user_id: The ID of the user requesting the redemption.

    Returns:
        A message indicating success or failure of the redemption.
    """
    code_upper = code.strip().upper()
    user_id_clean = user_id.strip()

    if user_id_clean not in REGISTERED_USERS:
        return f"Error: User ID '{user_id_clean}' is not registered."

    if code_upper not in VALID_CODES:
        return f"Error: Discount code '{code_upper}' is invalid."

    if code_upper in REDEEMED_CODES:
        return f"Error: Discount code '{code_upper}' has already been redeemed."

    # Mark the code as redeemed
    REDEEMED_CODES.add(code_upper)
    return f"Success: Discount code '{code_upper}' has been successfully redeemed for user '{user_id_clean}'."
