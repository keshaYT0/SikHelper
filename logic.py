import re
import os
import json
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Tuple, Dict
from config import (
    NICKNAME_BLOCK_PATTERN, 
    NICK_STRIP_CHARS, 
    REASON_DICT, 
    PERMA_MARKERS, 
    PERMA_HEADER, 
    TEMP_HEADER, 
    DAY_FORMS
)

class ParserLogic:
    @staticmethod
    def extract_nicknames(raw_text: str) -> List[str]:
        try:
            match = NICKNAME_BLOCK_PATTERN.search(raw_text)
            raw_block = match.group(1) if match else raw_text
            raw_parts = re.split(r'[\n,;]', raw_block)
            nicks = []
            valid_pattern = re.compile(r'^[a-zA-Z0-9_\-\.\[\]\@\#]+$')
            for part in raw_parts:
                cln = part.strip(NICK_STRIP_CHARS + " ")
                if cln and valid_pattern.match(cln) and not cln.isdigit():
                    if cln not in nicks: nicks.append(cln)
            return nicks
        except: return []

class LinguisticLogic:
    @staticmethod
    def format_ladder_verdict(rows_data: List[dict], global_dur: str, global_reason: str) -> str:
        if not rows_data:
            return ""

        # 1. Определяем ОБЩИЙ срок и ОБЩУЮ причину
        # Если заполнены глобальные поля — приоритет им. 
        # Если нет — берем данные из первой строки (от первого ника)
        final_dur = global_dur if global_dur else rows_data[0].get('duration', '1')
        raw_reason = global_reason if global_reason else rows_data[0].get('reason', '')

        # 2. Обработка магии "жб"
        is_report = "жб" in raw_reason.lower()
        clean_input = raw_reason.lower().replace("жб", "").strip()
        
        # Перевод сокращений
        parts = re.split(r'[ \+\,]', clean_input)
        translated = [REASON_DICT.get(p.strip(), p.strip()) for p in parts if p.strip()]
        reason_text = " + ".join(translated) if translated else "нарушение"
        
        if is_report:
            reason_text += "+пред-жб"

        # 3. Генерируем заголовок
        if any(m in raw_reason.lower() for m in PERMA_MARKERS):
            header = PERMA_HEADER
        else:
            d_str = final_dur if final_dur else "1"
            header = TEMP_HEADER.format(d=d_str, day_form=LinguisticLogic.get_day_form(d_str))

        # 4. Собираем лестницу (Все ники с одной причиной)
        verdict_lines = [header]
        for row in rows_data:
            nick = row.get('nickname', 'unknown')
            verdict_lines.append(f"`{nick}` ({reason_text})")
        
        return "\n".join(verdict_lines)
    @staticmethod
    def get_day_form(n_str: str) -> str:
        try:
            n = int(n_str)
            if 11 <= n % 100 <= 14: return DAY_FORMS[2]
            if n % 10 == 1: return DAY_FORMS[0]
            if 2 <= n % 10 <= 4: return DAY_FORMS[1]
            return DAY_FORMS[2]
        except: return DAY_FORMS[2]

class ClipboardManager:
    @staticmethod
    def copy(text: str):
        import pyperclip
        pyperclip.copy(text)

@dataclass
class LogEntry:
    timestamp: str
    nicknames: List[str]
    duration: str
    reason: str
    verdict: str

class LogRepository:
    _LOG_FILE = "verdicts_archive.json"

    @classmethod
    def load(cls) -> List[LogEntry]:
        if not os.path.exists(cls._LOG_FILE):
            return []
        try:
            with open(cls._LOG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [LogEntry(**d) for d in data]
        except (json.JSONDecodeError, IOError):
            return []

    @classmethod
    def save(cls, history: List[LogEntry]):
        try:
            with open(cls._LOG_FILE, 'w', encoding='utf-8') as f:
                json.dump([asdict(e) for e in history], f, ensure_ascii=False, indent=2)
        except IOError:
            pass

class LogManager:
    _history: List[LogEntry] = []

    @classmethod
    def _ensure_loaded(cls):
        if not cls._history:
            cls._history = LogRepository.load()

    @classmethod
    def add_log(cls, nicknames: List[str], duration: str, reason: str, verdict: str):
        cls._ensure_loaded()
        entry = LogEntry(datetime.now().strftime("%H:%M:%S"), nicknames, duration, reason, verdict)
        cls._history.insert(0, entry)
        LogRepository.save(cls._history)

    @classmethod
    def get_logs(cls):
        cls._ensure_loaded()
        return cls._history

    @classmethod
    def remove_log(cls, idx: int):
        cls._ensure_loaded()
        if 0 <= idx < len(cls._history):
            del cls._history[idx]
            LogRepository.save(cls._history)
