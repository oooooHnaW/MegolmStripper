from pathlib import Path
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import hashlib
import hmac
import json

def ReadAndConvert(keyPath:Path):
    # Gets all line inside that key file
    allLines = []
    with open(keyPath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("-"):
                allLines.append(line)

    fullString = "".join(allLines)

    # Convert from base 64
    decoded = base64.b64decode(fullString+"="*(-len(fullString)%4))

    return decoded

# Decoding
def Version1Decoding(ByteString:bytes, password:str):
    # Splitting
    salt = ByteString[1:17]
    iv = ByteString[17:33]
    rounds = ByteString[33:37]
    payload = ByteString[37:len(ByteString)-32]
    hmac_sig = ByteString[len(ByteString)-32:len(ByteString)]

    # Changing values
    passwordByte = password.encode("utf-8")
    intRounds = int.from_bytes(bytes=rounds, byteorder="big")
    fullKey = hashlib.pbkdf2_hmac(hash_name="sha512", password=passwordByte, salt=salt, iterations=intRounds)
    aesKey = fullKey[0:32]
    hmacKey = fullKey[32:len(fullKey)]

    hmacReference =  hmac.new(key=hmacKey, msg=ByteString[:-32], digestmod=hashlib.sha256).digest()
    if not hmac.compare_digest(hmacReference,hmac_sig):
        raise ValueError("Bad passphrase/corrupted file")

    cipher = Cipher(algorithm=algorithms.AES(aesKey),mode=modes.CTR(iv))
    decryptor = cipher.decryptor()
    decryptedJSON = decryptor.update(payload) + decryptor.finalize()

    allKeys = json.loads(decryptedJSON)

    return allKeys

def main():
    # Gets the path of the file containing the key
    keyPath = input("File path: ")
    keyPath = Path(keyPath)

    # Passphrase needed to decrypt key and encrypt later on
    password = input("Passphrase entered: ")
    newPassword = input("New password if desired(leave blank if using old password): ")

    # Gets all room wanted to be decrypted keys for
    listOfRooms = {}

    getInput = True

    while getInput:
        RoomID = input("Desired RoomID(Leave blank if nothing else): ")
        if RoomID == "":
            getInput = False
        else:
            listOfRooms[RoomID] = ""

    # print(listOfRooms)

    decoded = ReadAndConvert(keyPath)

    # Format
    # [ Version (1B) | Salt (16B) | IV (16B) | Rounds (4B) | ... Ciphertext (N bytes) ... | HMAC (32B) ]
    # |<----------------- 37-byte Header ----------------->|<---------- Payload --------->|<- Footer ->|

    # Checks version
    version = decoded[0:1]

    if version == b"\x01":
        allKeys = Version1Decoding(decoded,password)

        print(allKeys)

if __name__ == "__main__":
    main()