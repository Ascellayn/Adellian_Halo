# MikaRoll Data Format
from typing import Literal, TypedDict, Optional;








type Adellian_Branches = Literal["Eleison", "Kyrie", "Server"];



class MikaRoll_PKGSrc(TypedDict):
	Data: str;
	Install: str;
	Uninstall: str;
	Update: str | None;



class MikaRoll_PKGOpt(TypedDict):
	Scripts: MikaRoll_PKGSrc;
	Name: str;
	Description: str;



class MikaRoll_Header(TypedDict):
	""" Adellian .MikaRoll JSON Format"""
	ID: str;
	Type: Literal["Adellian", "Debian"];
	Name: str;
	Description: str;
	Version: tuple[int, ...] | None;
	Required: list[Literal[Adellian_Branches]];
	Default: list[Literal[Adellian_Branches]];
	Dependencies: list[str];
	Conflicts: list[str];
	Options: list[MikaRoll_PKGOpt];
	Data: tuple[list[str], list[str]];
	Contains: Optional[list[int]]; # 1st number is amount of Script files, 2nd is Data files.
	Source: Optional[str];



class MikaRoll_Data(TypedDict):
	Scripts: dict[str, bytes];
	Data: dict[str, bytes];