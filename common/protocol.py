PROTOCOL_VERSION = 1

def attack_session_msg(module, label, target_ip, ts_start, ts_end = None, scenario = None, notes = None):
    return{
        "v": PROTOCOL_VERSION,
        "type": "attack_session",
        "module": module,  # "recon"/"dos"/"auth"/"web"/"spoofing"
        "true_label": label.name, # from common/labels.py
        "target_ip": target_ip,
        "ts_start": ts_start,
        "ts_end": ts_end,
        "scenario": scenario,
        "notes": notes
    }