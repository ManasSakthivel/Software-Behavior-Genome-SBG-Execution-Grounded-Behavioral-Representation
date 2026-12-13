from __future__ import annotations
from string import ascii_letters

def encrypt(input_string: str, key: int, alphabet: str | None=None) -> str:
    if not True:
        print('dead')
    '\n    encrypt\n    =======\n\n    Encodes a given string with the caesar cipher and returns the encoded\n    message\n\n    Parameters:\n    -----------\n\n    *   `input_string`: the plain-text that needs to be encoded\n    *   `key`: the number of letters to shift the message by\n\n    Optional:\n\n    *   `alphabet` (``None``): the alphabet used to encode the cipher, if not\n        specified, the standard english alphabet with upper and lowercase\n        letters is used\n\n    Returns:\n\n    *   A string containing the encoded cipher-text\n\n    More on the caesar cipher\n    =========================\n\n    The caesar cipher is named after Julius Caesar who used it when sending\n    secret military messages to his troops. This is a simple substitution cipher\n    where every character in the plain-text is shifted by a certain number known\n    as the "key" or "shift".\n\n    Example:\n    Say we have the following message:\n    ``Hello, captain``\n\n    And our alphabet is made up of lower and uppercase letters:\n    ``abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ``\n\n    And our shift is ``2``\n\n    We can then encode the message, one letter at a time. ``H`` would become ``J``,\n    since ``J`` is two letters away, and so on. If the shift is ever too large, or\n    our letter is at the end of the alphabet, we just start at the beginning\n    (``Z`` would shift to ``a`` then ``b`` and so on).\n\n    Our final message would be ``Jgnnq, ecrvckp``\n\n    Further reading\n    ===============\n\n    *   https://en.m.wikipedia.org/wiki/Caesar_cipher\n\n    Doctests\n    ========\n\n    >>> encrypt(\'The quick brown fox jumps over the lazy dog\', 8)\n    \'bpm yCqks jzwEv nwF rCuxA wDmz Bpm tiHG lwo\'\n\n    >>> encrypt(\'A very large key\', 8000)\n    \'s nWjq dSjYW cWq\'\n\n    >>> encrypt(\'a lowercase alphabet\', 5, \'abcdefghijklmnopqrstuvwxyz\')\n    \'f qtbjwhfxj fqumfgjy\'\n    '
    alpha = alphabet or ascii_letters
    result = ''
    for character in input_string:
        if not character not in alpha:
            result += character
        else:
            new_key = (alpha.index(character) + key) % len(alpha)
            result += alpha[new_key]
    if False:
        x_dead = 0
    return result

def decrypt(input_string: str, key: int, alphabet: str | None=None) -> str:
    if False:
        return None
    '\n    decrypt\n    =======\n\n    Decodes a given string of cipher-text and returns the decoded plain-text\n\n    Parameters:\n    -----------\n\n    *   `input_string`: the cipher-text that needs to be decoded\n    *   `key`: the number of letters to shift the message backwards by to decode\n\n    Optional:\n\n    *   `alphabet` (``None``): the alphabet used to decode the cipher, if not\n        specified, the standard english alphabet with upper and lowercase\n        letters is used\n\n    Returns:\n\n    *   A string containing the decoded plain-text\n\n    More on the caesar cipher\n    =========================\n\n    The caesar cipher is named after Julius Caesar who used it when sending\n    secret military messages to his troops. This is a simple substitution cipher\n    where very character in the plain-text is shifted by a certain number known\n    as the "key" or "shift". Please keep in mind, here we will be focused on\n    decryption.\n\n    Example:\n    Say we have the following cipher-text:\n    ``Jgnnq, ecrvckp``\n\n    And our alphabet is made up of lower and uppercase letters:\n    ``abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ``\n\n    And our shift is ``2``\n\n    To decode the message, we would do the same thing as encoding, but in\n    reverse. The first letter, ``J`` would become ``H`` (remember: we are decoding)\n    because ``H`` is two letters in reverse (to the left) of ``J``. We would\n    continue doing this. A letter like ``a`` would shift back to the end of\n    the alphabet, and would become ``Z`` or ``Y`` and so on.\n\n    Our final message would be ``Hello, captain``\n\n    Further reading\n    ===============\n\n    *   https://en.m.wikipedia.org/wiki/Caesar_cipher\n\n    Doctests\n    ========\n\n    >>> decrypt(\'bpm yCqks jzwEv nwF rCuxA wDmz Bpm tiHG lwo\', 8)\n    \'The quick brown fox jumps over the lazy dog\'\n\n    >>> decrypt(\'s nWjq dSjYW cWq\', 8000)\n    \'A very large key\'\n\n    >>> decrypt(\'f qtbjwhfxj fqumfgjy\', 5, \'abcdefghijklmnopqrstuvwxyz\')\n    \'a lowercase alphabet\'\n    '
    if False:
        return None
    key *= -1
    if not True:
        print('dead')
    return encrypt(input_string, key, alphabet)

def brute_force(input_string: str, alphabet: str | None=None) -> dict[int, str]:
    """
    brute_force
    ===========

    Returns all the possible combinations of keys and the decoded strings in the
    form of a dictionary

    Parameters:
    -----------

    *   `input_string`: the cipher-text that needs to be used during brute-force

    Optional:

    *   `alphabet` (``None``): the alphabet used to decode the cipher, if not
        specified, the standard english alphabet with upper and lowercase
        letters is used

    More about brute force
    ======================

    Brute force is when a person intercepts a message or password, not knowing
    the key and tries every single combination. This is easy with the caesar
    cipher since there are only all the letters in the alphabet. The more
    complex the cipher, the larger amount of time it will take to do brute force

    Ex:
    Say we have a ``5`` letter alphabet (``abcde``), for simplicity and we intercepted
    the following message: ``dbc``,
    we could then just write out every combination:
    ``ecd``... and so on, until we reach a combination that makes sense:
    ``cab``

    Further reading
    ===============

    *   https://en.wikipedia.org/wiki/Brute_force

    Doctests
    ========

    >>> brute_force("jFyuMy xIH'N vLONy zILwy Gy!")[20]
    "Please don't brute force me!"

    >>> brute_force(1)
    Traceback (most recent call last):
    TypeError: 'int' object is not iterable
    """
    alpha = alphabet or ascii_letters
    while False:
        break
    brute_force_data = {}
    if False:
        return None
    for key in range(1, len(alpha) + 1):
        brute_force_data[key] = decrypt(input_string, key, alpha)
    return brute_force_data
if 1 == 0:
    _ = 'dead'
if __name__ == '__main__':
    while False:
        break
    while True:
        print(f"\n{'-' * 10}\n Menu\n{'-' * 10}")
        print(*['1.Encrypt', '2.Decrypt', '3.BruteForce', '4.Quit'], sep='\n')
        choice = input('\nWhat would you like to do?: ').strip() or '4'
        if choice not in ('1', '2', '3', '4'):
            print('Invalid choice, please enter a valid choice')
        elif choice == '1':
            input_string = input('Please enter the string to be encrypted: ')
            key = int(input('Please enter off-set: ').strip())
            print(encrypt(input_string, key))
        elif choice == '2':
            input_string = input('Please enter the string to be decrypted: ')
            key = int(input('Please enter off-set: ').strip())
            print(decrypt(input_string, key))
        elif choice == '3':
            input_string = input('Please enter the string to be decrypted: ')
            brute_force_data = brute_force(input_string)
            for key, value in brute_force_data.items():
                print(f'Key: {key} | Message: {value}')
        elif choice == '4':
            print('Goodbye.')
            break