from pathlib import Path
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import hashlib
import hmac
import json
import os
from datetime import datetime
import textwrap
from getpass import getpass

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

def ConvertAndWrite(ciphertext:bytes, name:str):

    # Create exports folder
    Path("exports").mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = "exports/" + name + "-" + timestamp + ".txt"

    # Convert to base 64
    encoded = base64.b64encode(ciphertext)
    encoded = encoded.rstrip(b"=").decode("ascii")

    # Convert encoded into 64 character lengths strings
    allLines = ["-----BEGIN MEGOLM SESSION DATA-----"]

    payload = textwrap.wrap(encoded,width=64)
    allLines = allLines + payload

    allLines.append("-----END MEGOLM SESSION DATA-----")

    # Writing
    with open(filename, "x", encoding="utf-8") as f:
        for line in allLines:
            f.write(line+"\n")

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

    # Gets key and splits it into both parts
    fullKey = hashlib.pbkdf2_hmac(hash_name="sha512", password=passwordByte, salt=salt, iterations=intRounds)
    aesKey = fullKey[0:32]
    hmacKey = fullKey[32:len(fullKey)]

    # Verifies HMAC
    hmacReference =  hmac.new(key=hmacKey, msg=ByteString[:-32], digestmod=hashlib.sha256).digest()
    if not hmac.compare_digest(hmacReference,hmac_sig):
        raise ValueError("Bad passphrase/corrupted file")

    # Decrypting payload
    cipher = Cipher(algorithm=algorithms.AES(aesKey),mode=modes.CTR(iv))
    decryptor = cipher.decryptor()
    decryptedJSON = decryptor.update(payload) + decryptor.finalize()

    # Convert to a list of dictionaries of each room
    allKeys = json.loads(decryptedJSON)

    return allKeys

# Encoding algorithm
def Version1Encoding(payload:list, password:str):
    # Initialisation
    jsonFile = json.dumps(payload)
    iv = os.urandom(16)
    salt = os.urandom(16)
    rounds = 500000
    version = b"\x01"

    # IV fixing to follow specifications
    iv = bytearray(iv)
    iv[8] &= 0x7F
    iv = bytes(iv)

    # Creating the key
    passphrase = password.encode("utf-8")
    fullKey = hashlib.pbkdf2_hmac(hash_name="sha512", password=passphrase,salt=salt, iterations=rounds, dklen=64)
    aesKey = fullKey[0:32]
    hmacKey = fullKey[32:len(fullKey)]

    # Encrypting JSON
    JSONByteString = jsonFile.encode("utf-8")
    cipher = Cipher(algorithm=algorithms.AES(aesKey),mode=modes.CTR(iv))
    encryptor = cipher.encryptor()
    encryptedJSON = encryptor.update(JSONByteString) + encryptor.finalize()

    HMACVerify = version + salt + iv + rounds.to_bytes(length=4, byteorder="big") + encryptedJSON

    # Creating HMAC
    hmac_sig = hmac.new(key=hmacKey, msg=HMACVerify, digestmod=hashlib.sha256).digest()
    finalCiphertext = HMACVerify + hmac_sig

    return finalCiphertext

# Searching algorithm to go through all sessionIDs and finding corresponding sessionIDs for RoomIDs in desiredRooms set.
def RoomIDSearch(sessions:list, rooms:set):
    desiredSessions = []
    for session in sessions:
        roomID = session["room_id"]
        if roomID in rooms:
            desiredSessions.append(session)

    return desiredSessions

def main():
    # Gets the path of the file containing the key
    keyPath = input("File path: ")
    keyPath = Path(keyPath)
    fileName = keyPath.stem

    # Passphrase needed to decrypt key and encrypt later on
    password = getpass("Passphrase entered: ")
    newPassword = getpass("New password if desired(leave blank if using old password): ")
    if len(newPassword) == 0:
        newPassword = password

    # Gets all room wanted to be decrypted keys for
    desiredRooms = set()

    getInput = True

    while getInput:
        RoomID = input("Desired RoomID(s) - Check documentation for accepted formats (Leave blank if nothing else, leave fully blank if just want to swap passphrase): ").split()
        RoomIDs = set(RoomID)

        if len(RoomIDs) == 0:
            getInput = False
        else:
            desiredRooms.update(RoomIDs)

    decoded = ReadAndConvert(keyPath)

    # Format
    # [ Version (1B) | Salt (16B) | IV (16B) | Rounds (4B) | ... Ciphertext (N bytes) ... | HMAC (32B) ]
    # |<----------------- 37-byte Header ----------------->|<---------- Payload --------->|<- Footer ->|

    # Checks version
    version = decoded[0:1]

    if version == b"\x01":
        allKeys = Version1Decoding(decoded,password)
        if len(desiredRooms) == 0:
            desiredSessions = allKeys
        else:
            desiredSessions = RoomIDSearch(allKeys, desiredRooms)

        ciphertext = Version1Encoding(desiredSessions, newPassword)
        ConvertAndWrite(ciphertext, name=fileName)
    else:
        raise ValueError(f"Undefined version: {version}")

if __name__ == "__main__":
    main()