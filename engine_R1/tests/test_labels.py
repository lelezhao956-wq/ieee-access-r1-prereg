"""Test 1: language labels of every condition in both directions."""
import pytest

from conftest import ITEM_ENZH, ITEM_ZHEN
from fourdpof.conditions_r1 import REGISTRY, build_messages, lang_labels

EXPECT = {
    ("zh", "enzh"): ("源文（英语）：", "译文（中文）："),
    ("zh", "zhen"): ("源文（中文）：", "译文（英语）："),
    ("en", "enzh"): ("Source text (English): ", "Translation (Chinese): "),
    ("en", "zhen"): ("Source text (Chinese): ", "Translation (English): "),
}


@pytest.mark.parametrize("cond", [c for c in REGISTRY if REGISTRY[c]["kind"] == "json" and REGISTRY[c]["label_mode"] == "direction"])
@pytest.mark.parametrize("item", [ITEM_ENZH, ITEM_ZHEN], ids=["enzh", "zhen"])
def test_direction_labels(cond, item):
    user = build_messages(cond, item)[-1]["content"]
    s, t = EXPECT[(REGISTRY[cond]["prompt_lang"], item["direction"])]
    assert user.startswith(s + item["source_clean"] + "\n" + t + item["candidate_mt_clean"])


@pytest.mark.parametrize("cond", [c for c in REGISTRY if c.endswith("_WRONGLABEL")])
@pytest.mark.parametrize("item", [ITEM_ENZH, ITEM_ZHEN], ids=["enzh", "zhen"])
def test_wronglabel_reproduces_july(cond, item):
    user = build_messages(cond, item)[-1]["content"]
    assert user.startswith("源文（英语）：" + item["source_clean"] + "\n译文（中文）：")
    assert lang_labels(cond, item["direction"]) == ("英语", "中文")


@pytest.mark.parametrize("cond", [c for c in REGISTRY if c.endswith("_WRONGLABEL")])
def test_wronglabel_byte_identical_to_july_code(cond):
    """*_WRONGLABEL == the July verbatim builder called the July way (2 args)."""
    import importlib.util, os, sys
    base = REGISTRY[cond]["base"]
    july_dir = os.path.join(os.path.dirname(__file__), "..", "fourdpof_july_verbatim")
    # import the July package under a different name
    spec = importlib.util.spec_from_file_location("fourdpof_july", os.path.join(july_dir, "__init__.py"),
                                                  submodule_search_locations=[july_dir])
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fourdpof_july"] = mod
    spec.loader.exec_module(mod)
    from fourdpof_july.prompts_dev import DEV_CONDITIONS as JULY
    s, u = JULY[base](ITEM_ZHEN["source_clean"], ITEM_ZHEN["candidate_mt_clean"])
    msgs = build_messages(cond, ITEM_ZHEN)
    assert msgs[0]["content"] == s and msgs[1]["content"] == u


@pytest.mark.parametrize("cond", ["baseline_flat", "matched_length_flat", "four_d_full", "ablate_D1", "filler_D3"])
def test_enzh_correct_label_identical_to_july(cond):
    """For EN->ZH the July labels were already right: the R1 prompt must be byte-identical to July."""
    from fourdpof.prompts_dev import DEV_CONDITIONS
    from fourdpof.prompts_filler_ablation import FILLER_CONDITIONS
    reg = {**DEV_CONDITIONS, **FILLER_CONDITIONS}
    s, u = reg[cond](ITEM_ENZH["source_clean"], ITEM_ENZH["candidate_mt_clean"])
    msgs = build_messages(cond, ITEM_ENZH)
    assert (msgs[0]["content"], msgs[1]["content"]) == (s, u)


@pytest.mark.parametrize("item", [ITEM_ENZH, ITEM_ZHEN], ids=["enzh", "zhen"])
def test_gemba_labels(item):
    user = build_messages("GEMBA-MQM", item)[-1]["content"]
    sl, tl = ("English", "Chinese") if item["direction"] == "enzh" else ("Chinese", "English")
    assert user.startswith(f"{sl} source:\n```{item['source_clean']}```\n{tl} translation:\n```{item['candidate_mt_clean']}```")


def test_registry_complete():
    need = (["baseline_flat", "matched_length_flat", "four_d_full"]
            + [f"ablate_D{i}" for i in range(1, 5)] + [f"filler_D{i}" for i in range(1, 5)] + ["GEMBA-MQM"]
            + [f"{c}_EN" for c in ["baseline_flat", "matched_length_flat", "four_d_full"]]
            + [f"{c}_WRONGLABEL" for c in ["baseline_flat", "matched_length_flat", "four_d_full"]])
    assert sorted(need) == sorted(REGISTRY)
