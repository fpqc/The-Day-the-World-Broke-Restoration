"""Check ordered native events from the private valve checkpoint routes."""
import argparse
from pathlib import Path


def scene(guid):
    return "'Scene Started' to " + guid + " "


def item(action, guid):
    return f"'{action}Artifact' to 3cbed7 'ekit' with value Object {guid} "


pod = "Modifier 1ed869 'SS->freePods+=1' consumed"
stop = "'Stop' to c7987 'DiodeWalks.aiff'"
leave = [scene("38885"), item("Delete", "53506"), scene("e5f45"), scene("23f755"),
         pod, "'Play' to c7987 'DiodeWalks.aiff'", stop, scene("10a81e"), scene("23d5b")]
routes = {
    "metal": [item("Insert", "52e04"), scene("1e67c8"), item("Delete", "52e04"),
              "Modifier 4af88 ", "Modifier 71ee1 "] + leave + [scene("adef")],
    "reload": leave,
    "sludge-request": [scene(g) for g in "325687 29a7b 2c9f2 36888 a961d d1b29 d9bc8 d9bc8".split()],
    "photo": [scene(g) for g in "32618c b0af 50782 315c0d 4d071 e2d52 e6ec9 656e9 96008".split()]
             + [item("Insert", "53a8c"), scene("1e58f6")],
    "hat": [scene(g) for g in "91755 90b26 8ef65 938a1".split()]
           + ["'ingot' to 1f7898", scene("a4cef"), item("Delete", "53a8c")],
}
routes["song-reload"] = [scene("f578a"), scene("d3506"), item("Delete", "559e2"), item("Insert", "52ed8")]
routes["song"] = routes["hat"] + [scene("5691a"), scene("4bf39"), item("Insert", "559e2")] + routes["song-reload"]
routes["lens"] = [scene("4090c"), item("Delete", "51afd"), scene("181002"), scene("18a76a"),
                  scene("efc59"), "Modifier 1eea30 'SS->freePods+=1' consumed", scene("8468")]
routes["carbine"] = routes["song"] + [
    scene("1222b"), item("Delete", "52ed8"), item("Insert", "50223"),
    scene("1f45c"), item("Delete", "50223"), item("Insert", "54af1"),
    scene("292c9"), item("Delete", "54af1"), item("Insert", "51afd")] + routes["lens"]
routes["phlange"] = [scene(g) for g in
                     "323668 42f55b 18a835 54c9d 1888b2 581fe 18ae59 5976c 18d85a 1eb937".split()]
routes["phlange"] += ["Modifier 1f6dc8 ", scene("d0149"), scene("a9b7")]
routes["late-phone"] = routes["song-reload"] + [scene("3292f4"), scene("97f3"), scene("21a8b")] + routes["phlange"]
routes["clear"] = leave[:-1] + [
    "'allout' to 281987", scene("157c1a"), "'Play' to 154c24 'VPVCS01'",
    "'At Last Cell' to 154c24", "Modifier 10cbc9 ", scene("23d5b")]
routes["ambient"] = routes["clear"][:-1] + [
    "'playPod' to d84434 'AmbientSound' with value 'Pod Room Amb Final.aiff'",
    # Unpause is only emitted if the element was paused before Play.
    "'Stop' to d84434", "'Preload Media' to d84434", "'Play' to d84434",
    "Object d84434 'AmbientSound' posted message (201,0) 'Play' to d84434", scene("23d5b")]
panel = scene("1995e9")
gate = scene("dbd7d6")
check_code = "'checksequence' to 19cc11"
accepted = "'sequenceOK' to 19cc11"
routes["waterfall"] = [
    scene("23d5b"), scene("adef"), item("Insert", "50619"), scene("dd412c"),
    scene("dcd700"), "'UseArtifact' to dd30d7", item("Delete", "50619"),
    scene("177fba"), scene("53c3a"), scene("dc552a"), scene("16ed64"), gate]
routes["back"] = [
    gate, scene("19cc11"), "'disableControlbar' to 3cf8b5", panel, check_code, "'sequenceBad' to 19cc11", gate,
    "'enableControlbar' to eebdf", "'barStopped' to 3cf8b5", scene("378ed0")]
routes["back-kit"] = routes["back"] + [
    gate, panel, gate, "'enableControlbar' to eebdf", "'barStopped' to 3cf8b5",
    "'Mouse Up' to 3cbed7 'ekit'", "'ShowArtifact' to 3cdbd0 'note'"]
routes["ending"] = [
    gate, panel, check_code, accepted, scene("e6942"), "'Mouse Up' to ed409",
    scene("ea4f1"), "'Play' to ea6b2", "'At Last Cell' to ea6b2", scene("5969f"),
    "'Play' to 48d38", scene("5d8be"), scene("fffc8"), scene("4ec96"),
    scene("1054fc"), "'Close Project' to 148943"]
routes["four"] = [scene(g) + "'notinpod'" for g in ("adef", "a9b7", "c005", "8468")] + [
    "'Mouse Up' to 3cbed7 'ekit'", "'ShowArtifact' to 3cdbd0 'note'"]
for row, button in enumerate(("3ce312", "3cb2ca"), 1):
    routes[f"call-{row}"] = [
        scene("21a8b"), "'Mouse Up' to 16a42 '1 Key'", "'startVP' to 21a8b",
        "'setmToonasset' to da0d", "'setgptr' to da0d", scene("97f3"),
        "'At Last Cell' to 1cbb1d", f"'Mouse Up' to {button} 'response{row}'",
        "'return' to da0d", scene("21a8b")]


def check(path, route):
    log = path.read_text(errors="replace")
    pos = 0
    for event in routes[route]:
        if event in (stop, pod, "'allout' to 281987", "'At Last Cell' to 154c24") or "Artifact'" in event:
            if log.count(event) != 1:
                raise ValueError(f"Expected one {event}, got {log.count(event)}")
        start = log.find(event, pos)
        if start < 0:
            raise ValueError(f"{path} missing or out of order: {event}")
        pos = start + len(event)
    # A continuous run can later consume the picture legitimately in CT10.
    if route == "photo" and item("Delete", "53a8c") in log.partition(scene("a4cef"))[0]:
        raise ValueError("Picture consumed on missing-ingot branch")
    if route.startswith("call-"):
        for error in ("error in (8efc ", "error in (c130 "):
            if error in log[:pos]:
                raise ValueError(error)
    if route.startswith("back") and accepted in log[:pos]:
        raise ValueError("Incomplete border code was accepted")
    if route == "ending" and log.count(accepted) != 1:
        raise ValueError("Expected a single successful border submit")
    print(path, route, "passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", choices=routes)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    check(args.log, args.route)
