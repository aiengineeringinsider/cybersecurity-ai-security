import pathlib
import pytest
from sigma_test import load, matches
RULE = load(pathlib.Path(__file__).with_name("rule.yml"))
def event(parent, child, line=""):
    return {"ParentImage": "C:\\x\\" + parent, "Image": "C:\\x\\" + child, "CommandLine": line}
ADDIN = {"ParentImage": r"C:\Program Files\Microsoft Office\EXCEL.EXE", "Image": r"C:\Windows\System32\cmd.exe",
         "CommandLine": r'cmd.exe /c "C:\Program Files\Tidewell\InvoiceAddin\export.cmd"'}
@pytest.mark.parametrize("change", [{"CommandLine": ADDIN["CommandLine"] + " & echo x"}, {"CommandLine": "powershell -c dir \\Tidewell\\InvoiceAddin\\"},
                                    {"ParentImage": r"C:\x\winword.exe"}, {"Image": r"C:\Users\Public\cmd.exe"}])
def test_exception_is_narrow(change): assert matches(RULE, ADDIN | change)
@pytest.mark.parametrize("e", [event("WINWORD.EXE", "powershell.exe"), event("excel.exe", "cmd.exe", "cmd /c dir")])
def test_attack_is_found(e): assert matches(RULE, e)
@pytest.mark.parametrize("e", [event("explorer.exe", "powershell.exe"), event("winword.exe", "splwow64.exe"),
                               ADDIN])
def test_normal_is_quiet(e): assert not matches(RULE, e)
def test_unknown_word():
    with pytest.raises(ValueError): matches({"detection": {"a": {"x": "1"}, "condition": "a and b"}}, {})
def test_rule_has_owner_information(): assert RULE["falsepositives"] and RULE["tags"]
