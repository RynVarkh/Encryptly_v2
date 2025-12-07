import random
import string

def generate_password(length=16):
    """
    Generate a password with:
    - Uppercase letters
    - Lowercase letters
    - Numbers
    - Specific symbols: ! @ # $ % & * ( )
    - Excluded: ^ _ - + =
    Length is fixed to 16 by default.
    """
    if length != 16:
        length = 16
        
    letters_upper = string.ascii_uppercase
    letters_lower = string.ascii_lowercase
    numbers = string.digits
    # Updated symbols excluding ^ _ - + =
    symbols = "!@#$%&*()"
    
    # Ensure at least one of each required type
    password_chars = [
        random.choice(letters_upper),
        random.choice(letters_lower),
        random.choice(numbers),
        random.choice(symbols)
    ]
    
    # Fill the rest
    all_allowed = letters_upper + letters_lower + numbers + symbols
    remaining_length = length - len(password_chars)
    
    for _ in range(remaining_length):
        password_chars.append(random.choice(all_allowed))
        
    random.shuffle(password_chars)
    
    return "".join(password_chars)