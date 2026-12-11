import sys
import time
from hashtable import HashTable
from hashfunc import hashfunc
from heap import MaxHeap
from quickselect import quickselect

def get_words(text_bytes):
    words = []
    current = []
    i = 0
    while i < len(text_bytes):
        b = text_bytes[i]
        
        if 48 <= b <= 57:
            current.append(b)
            i += 1
        elif 97 <= b <= 122:
            current.append(b)
            i += 1
        elif 65 <= b <= 90:
            current.append(b + 32)
            i += 1
        elif b == 0xD0 and i + 1 < len(text_bytes):
            b2 = text_bytes[i+1]
            if 0x90 <= b2 <= 0x9F:
                current.extend([0xD0, b2 + 32])
                i += 2
            elif 0xA0 <= b2 <= 0xAF:
                current.extend([0xD1, b2 - 32])
                i += 2
            elif 0xB0 <= b2 <= 0xBF:
                current.extend([0xD0, b2])
                i += 2
            elif b2 == 0x81:
                current.extend([0xD1, 0x91])
                i += 2
            else:
                if current:
                    words.append(bytes(current))
                    current = []
                i += 1
        elif b == 0xD1 and i + 1 < len(text_bytes):
            b2 = text_bytes[i+1]
            if 0x80 <= b2 <= 0x8F:
                current.extend([0xD1, b2])
                i += 2
            elif b2 == 0x91:
                current.extend([0xD1, 0x91])
                i += 2
            else:
                if current:
                    words.append(bytes(current))
                    current = []
                i += 1
        else:
            if current:
                words.append(bytes(current))
                current = []
            i += 1
            
    if current:
        words.append(bytes(current))
        
    return words

def main():
    bench_mode = False
    args = sys.argv[1:]
    if "--bench" in args:
        bench_mode = True
        args.remove("--bench")

    if len(args) != 4 or args[0] != "--method":
        return
        
    method = args[1]
    in_path = args[2]
    out_path = args[3]
    
    with open(in_path, "rb") as f:
        lines = f.read().split(b"\n")
        
    k = 0
    train_idx = -1
    header_state = 0 
    
    for idx, line in enumerate(lines):
        line = line.strip()
        if not line: continue
        
        if header_state == 0:
            if line.startswith(b"K "):
                try:
                    k = int(line[2:])
                    if k < 1 or k > 10**9: raise ValueError
                    header_state = 1
                except:
                    with open(out_path, "w") as f:
                        f.write(f"ERROR {idx+1} bad_header\n")
                    return
            else:
                with open(out_path, "w") as f:
                    f.write(f"ERROR {idx+1} bad_header\n")
                return
        elif header_state == 1:
            if line == b"TRAIN":
                train_idx = idx
                break
            else:
                with open(out_path, "w") as f:
                    f.write(f"ERROR {idx+1} bad_header\n")
                return
        
    if train_idx == -1:
        line_num = len(lines) if lines[-1] == b'' else len(lines) + 1
        with open(out_path, "w") as f:
            f.write(f"ERROR {line_num} bad_header\n")
        return
            
    dictionary = HashTable(hashfunc)
    next_id = 0
    train_emails = []
    errors = []
    query_idx = len(lines)
    
    for idx in range(train_idx + 1, len(lines)):
        line = lines[idx].strip()
        if not line: continue
        if line == b"QUERY":
            query_idx = idx
            break
            
        parts = line.split(b"||", 1)
        if len(parts) != 2:
            errors.append(f"ERROR {idx+1} bad_train_line")
            continue
            
        label = parts[0].strip()
        text = parts[1].strip()
        
        if not label or b" " in label or b"\t" in label:
            errors.append(f"ERROR {idx+1} bad_train_line")
            continue
            
        words = get_words(text)
        word_ids = set()
        for w in words:
            idx_in_dict = dictionary.find(w)
            if idx_in_dict is None:
                dictionary.insert(w, next_id)
                idx_in_dict = next_id
                next_id += 1
            word_ids.add(idx_in_dict)
            
        train_emails.append((label, word_ids, idx + 1))
        
    queries = []
    for idx in range(query_idx + 1, len(lines)):
        line = lines[idx].strip()
        if line:
            queries.append(line)
            
    with open(out_path, "w", encoding="utf-8") as f:
        for err in errors:
            f.write(err + "\n")
            
        for q_num, q_text in enumerate(queries, 1):
            q_words = get_words(q_text)
            # ИСПРАВЛЕНИЕ 1: Считаем длину запроса по всем уникальным словам
            q_unique_len = len(set(q_words)) 
            
            q_ids = set()
            for w in q_words:
                idx_in_dict = dictionary.find(w)
                if idx_in_dict is not None:
                    q_ids.add(idx_in_dict)
                    
            candidates = []
            for label, t_ids, line_num in train_emails:
                # ИСПРАВЛЕНИЕ 2: Используем q_unique_len
                dist = q_unique_len + len(t_ids) - 2 * len(q_ids.intersection(t_ids))
                candidates.append((dist, line_num, label))
                
            if not candidates:
                f.write(f"Q {q_num} -\n")
                continue
            
            t_start = time.perf_counter()
            
            if len(candidates) <= k:
                best_k = candidates
            else:
                if method == "sort":
                    candidates.sort()
                    best_k = candidates[:k]
                elif method == "heap":
                    h = MaxHeap()
                    for c in candidates:
                        if h.size() < k:
                            h.push(c)
                        else:
                            if c < h.peek_max():
                                h.pop_max()
                                h.push(c)
                    best_k = h.heap
                elif method == "select":
                    best_k = quickselect(candidates, k)
            
            # ИСПРАВЛЕНИЕ 3: Всегда сортируем best_k в конце
            best_k.sort()
            
            t_end = time.perf_counter()
            
            if bench_mode:
                print(f"{len(train_emails)} {method} {t_end - t_start}", file=sys.stderr)
                    
            votes = {}
            for d, l_num, lbl in best_k:
                votes[lbl] = votes.get(lbl, 0) + 1
                
            max_votes = 0
            winner = None
            for d, l_num, lbl in best_k:
                if votes[lbl] > max_votes:
                    max_votes = votes[lbl]
                    winner = lbl
                    
            out_str = f"Q {q_num} {winner.decode('utf-8')}"
            for d, l_num, lbl in best_k:
                out_str += f" {l_num}:{d}"
            f.write(out_str + "\n")

if __name__ == "__main__":
    main()