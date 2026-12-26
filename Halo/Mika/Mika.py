"""
Adellian "Mika" Archive Utility
JSON-ish Formatted XZ Compressed Pickle'd File


## MikaRoll Archive File Format
```hex
4D 69 6B 61 52 6F 6C 6C     # File Signature ("MikaRoll")
XX XX XX                    # MikaRoll Version (append each byte as a Little Endian int)
         YY YY              # Size of MikaRoll Header (Max 64KiB) - (stored in Little Endian)
               ?? ?? ??     # Reserved Bytes for future versions
7zXZ{MikaRoll_Header}       # 7zXZ Compressed MikaRoll Header
7zXZ{Pickle(MikaRoll_Data)} # MikaRoll Data, Pickle'd and then 7zXZ Compressed
```
"""
from .Globals import *;
from . import Type;








# TSNA does not support Bytes as of v7a5, so we have these intermediate functions instead
def __Read(P: str) -> bytes:
	with open(P, "r+b") as F: return F.read();



def __Write(P: str, D: bytes) -> None:
	File.Path.require(P);
	with open(P, "w+b") as F: F.write(D);





def __Archiver(BASE: str, P: str = ".", MikaArchive: dict[str, bytes] | None = None) -> dict[str, bytes]:
	if (not MikaArchive): MikaArchive = {};
	T: File.Folder_Contents = File.ls(BASE + "/");

	for f in T[1]: MikaArchive[f"{P}/{f}"] = __Read(f"{BASE}/{f}");
	for f in T[0]: MikaArchive = MikaArchive | __Archiver(f"{BASE}/{f}", f"{P}/{f}");

	return MikaArchive;



def __ArchiverLS(BASE: str, P: str = ".", MikaArchive: int | None = None) -> int:
	if (not MikaArchive): MikaArchive = 0;
	T: File.Folder_Contents = File.ls(BASE + "/");

	MikaArchive += len(T[1]);
	for f in T[0]: MikaArchive += __ArchiverLS(f"{BASE}/{f}", f"{P}/{f}");

	return MikaArchive;










# Util Functions
class Roll:
	@staticmethod
	def cake(PATH: str, OUTPUT: str, HEADER: str | Type.MikaRoll_Header, Option: str, SOURCE: str) -> None:
		""" Creates a new MikaRoll Archive. """
		LogPrefix: str = f"{String.ASCII.Text.Bold}{OUTPUT}{String.ASCII.Text.Reset} |";
		Log.info(f"Mika Roller Utility - {TSNA.version(VERSION)}");
		Log.stateless(f"{LogPrefix} Rolling {OUTPUT}...");
		Log.stateless(f"{LogPrefix} Reading HEADER...");
		if (not isinstance(HEADER, str)): mr_header: Type.MikaRoll_Header = HEADER;
		else:
			p: str = f"{PATH}/.adellian/{HEADER}";
			if (not File.exists(p)): raise FileNotFoundError(f"HEADER \"{PATH}/.adellian/{HEADER}\" does not exist.");
			mr_header: Type.MikaRoll_Header = cast(Type.MikaRoll_Header, File.readJSON(p)); del p;
		del HEADER;
		Log.ok();



		Log.stateless(f"{LogPrefix} Validating HEADER...");
		# Option Verification
		pkgopt: Type.MikaRoll_PKGOpt | None = None;
		for opt in mr_header["Options"]:
			if (opt["Name"] == Option): pkgopt = opt; break;
		if (not pkgopt): raise NotFound(f"Option \"{Option}\" not found.");
		mr_header["Options"] = [pkgopt];
		del Option; del pkgopt;
		Log.ok();





		Log.stateless(f"{LogPrefix} Adding Cutlery...");
		scripts: dict[str, bytes] = __Archiver(f"{PATH}/.adellian/{mr_header['Options'][0]['Scripts']['Data']}/");
		Log.ok(f"{len(scripts.keys())} files");



		Log.stateless(f"{LogPrefix} Cooking Roll...");
		archive: dict[str, bytes] = {};
		for f in mr_header["Data"][0]: archive = archive | __Archiver(f"{PATH}/{f}", f"./{f}"); # Folders
		for f in mr_header["Data"][1]: archive[f"./{f}"] = __Read(f"{PATH}/{f}"); # Files
		Log.ok(f"{len(archive.keys())} files");
		del PATH;






		Log.stateless(f"{LogPrefix} Wrapping Roll...");
		MR_Data: bytes = pickle.dumps({
			"Scripts": scripts,
			"Data": archive
		});
		size_uncompressed: float = round(len(MR_Data) / 1024, 2);
		Log.ok(f"{size_uncompressed}KiB - Uncompressed");
		mr_header["Contains"] = [len(scripts), len(archive)];
		mr_header["Source"] = SOURCE;
		del scripts; del archive;



		Log.stateless(f"{LogPrefix} Packaging Roll...");
		MR_Data = lzma.compress(MR_Data, format=lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME);
		size_compressed: float = round(len(MR_Data) / 1024, 2);
		Log.ok(f"{size_compressed}KiB - Compressed ({-100 + (round((size_compressed / size_uncompressed) * 100, 2))}%)");
		del size_compressed; del size_uncompressed;


		Log.stateless(f"{LogPrefix} Labeling Roll...");
		MR_Header: bytes = lzma.compress(json.dumps(mr_header).encode("utf-8"), format=lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME);
		if (len(MR_Header) > 65536): raise OverflowError(f"Type.MikaRoll_Header is over 64KiB in size! ({len(MR_Header)} Bytes)");
		Log.ok();
		del mr_header;

		Log.stateless(f"{LogPrefix} Shipping Roll...");
		with open(OUTPUT, "w+b") as f: f.write(b""); # Clear entire file...
		with open(OUTPUT, "a+b") as MikaRoll: # Because to save on memory we'll use append.
			MikaRoll.write(ROLL_SIGNATURE + ROLL_VERSION + len(MR_Header).to_bytes(2, "little") + ROLL_RESERVED + MR_Header);
			del MR_Header;
			MikaRoll.write(MR_Data);
			del MR_Data;
		

		Log.ok();
		Log.ok(); # Don't forget the first awaited



	@staticmethod
	def header(PATH: str, HEADER: str | Type.MikaRoll_Header, SOURCE: str) -> Type.MikaRoll_Header:
		""" Only create the finished header of a MikaRoll, intended to be used only by Nagisa Package Distributor """
		LogPrefix: str = f"{String.ASCII.Text.Bold}{PATH}{String.ASCII.Text.Reset} |";
		Log.info(f"Mika Roller Utility - {TSNA.version(VERSION)}");
		Log.stateless(f"{LogPrefix} Reading HEADER...");
		if (not isinstance(HEADER, str)): mr_header: Type.MikaRoll_Header = HEADER;
		else:
			p: str = f"{PATH}/.adellian/{HEADER}";
			if (not File.exists(p)): raise FileNotFoundError(f"HEADER \"{PATH}/.adellian/{HEADER}\" does not exist.");
			mr_header: Type.MikaRoll_Header = cast(Type.MikaRoll_Header, File.readJSON(p)); del p;
		del HEADER;
		Log.ok();



		archive: int = 0;
		Log.stateless(f"{LogPrefix} Adding Cutlery...");
		scripts: int = __ArchiverLS(f"{PATH}/.adellian/{mr_header['Options'][0]['Scripts']['Data']}/");
		Log.ok(f"{scripts} files");



		Log.stateless(f"{LogPrefix} Cooking Roll...");
		for f in mr_header["Data"][0]: archive = archive | __ArchiverLS(f"{PATH}/{f}", f"./{f}"); # Folders
		archive += len(mr_header["Data"][1]); # Files
		Log.ok(f"{archive} files");
		del PATH;

		mr_header["Contains"] = [scripts, archive];
		mr_header["Source"] = SOURCE;
		return mr_header;










# Unrolling Utils
class Unroll:
	@staticmethod
	def cake(Wildcard: str | bytes, Max: int = -1, Seek: int = -1) -> bytes:
		match Wildcard:
			case str():
				with open(Wildcard, "r+b") as f:
					if (Seek != -1): f.seek(Seek);
					if (Max == -1): return f.read();
					return f.read(Max);
			case bytes():
				if (Seek != -1 and Max != -1): return Wildcard[Seek:Max+Seek];
				if (Seek != -1 and Max == -1): return Wildcard[Seek:];
				if (Seek == -1 and Max != -1): return Wildcard[:Max];
				return Wildcard;



	@staticmethod
	def version(MikaRoll: str | bytes) -> bytes:
		return Unroll.cake(MikaRoll, 16)[8:11];



	@staticmethod
	def valid(MikaRoll: str | bytes, Raise: bool = True) -> bool:
		if (MikaRoll[:8] != ROLL_SIGNATURE):
			msg: str = f"Invalid Signature: {MikaRoll[:8]}";
			if (Raise): raise Exception(msg);
			Log.error(msg);
			return False;
	
		CAKE_VERSION: bytes = Unroll.version(MikaRoll);
		if (CAKE_VERSION[0] != ROLL_VERSION[0]):
			msg: str = f"MikaRoller Utility is out of date! (File is of version \"v{'.'.join([str(x) for x in VERSION])}\" but we're running {'.'.join(String.ifyArray(VERSION))}!)";
			if (Raise): raise Exception(msg);
			Log.error(msg);
			return False;

		return True;



	@staticmethod
	def headerSize(MikaRoll_Signature: bytes) -> int:
		return int.from_bytes(MikaRoll_Signature[11:13], "little");



	@staticmethod
	def header(MikaRoll: str | bytes) -> Type.MikaRoll_Header:
		return json.loads(
			lzma.decompress( # Signature → Header Size → Only Header → Decompress → Load JSON
				Unroll.cake(MikaRoll, Unroll.headerSize(Unroll.cake(MikaRoll, 16)), 16),
				lzma.FORMAT_XZ
			)
		);










__all__: list[str] = [
	"VERSION",
	"Roll",
	"Unroll"
];