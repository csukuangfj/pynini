#!/usr/bin/env python3
"""Tests NeMo-text-processing against the installed pynini wheels.

Mirrors the Colab tutorial
NeMo-text-processing/tutorials/Text_(Inverse)_Normalization.ipynb:
text normalization, sentence/list/file processing, the evaluation
workload, and inverse text normalization. The NormalizerWithAudio section
of the notebook is not run here: it generates extended (non-deterministic)
grammars and takes minutes per run.

Run from outside the source tree (e.g. from tests/) so `import pynini`
resolves to the installed wheel.
"""

import os
import sys
import tempfile


def main() -> int:
    import nemo_text_processing  # noqa: F401
    import pynini

    print(f"pynini: {pynini.__version__} ({pynini.__file__})")

    from nemo_text_processing.text_normalization.normalize import Normalizer

    normalizer = Normalizer(input_case="cased", lang="en")

    # Cell 12: normalize example string input.
    written = "We paid $123 for this desk."
    normalized = normalizer.normalize(written, punct_post_process=True)
    print(f"TN: {normalized!r}")
    assert normalized == (
        "We paid one hundred and twenty three dollars for this desk."
    ), normalized

    # Cell 14: split long text into sentences and normalize each.
    written = "Mr. Smith paid $111 in U.S.A. on Dec. 17th. We paid $123 for this desk."
    sentences = normalizer.split_text_into_sentences(written)
    print(f"SPLIT: {sentences!r}")
    assert sentences == [
        "Mr. Smith paid $111 in U.S.A. on Dec. 17th.",
        "We paid $123 for this desk.",
    ], sentences
    normalized_list = normalizer.normalize_list(sentences)
    print(f"LIST: {normalized_list!r}")
    assert normalized_list == [
        "mister Smith paid one hundred and eleven dollars in USA on december seventeenth.",
        "We paid one hundred and twenty three dollars for this desk.",
    ], normalized_list

    # Cells 16-19: normalize a list of lines read from a file.
    data = ["The alarm went off at 10:00a.m.", "I received $123"]
    normalized_data = normalizer.normalize_list(data, punct_post_process=True)
    print(f"FILE: {normalized_data!r}")
    assert normalized_data == [
        "The alarm went off at ten AM",
        "I received one hundred and twenty three dollars",
    ], normalized_data

    # Cells 21-25: the evaluation workload; the expected normalized
    # sentences are in the evaluation file itself.
    from nemo_text_processing.text_normalization.data_loader_utils import (
        evaluate,
        load_files,
        training_data_to_sentences,
    )

    eval_text = (
        "PLAIN\ton\t<self>\n"
        "DATE\t22 july 2012\tthe twenty second of july twenty twelve\n"
        "PLAIN\tthey\t<self>\n"
        "PLAIN\tworked\t<self>\n"
        "PLAIN\tuntil\t<self>\n"
        "TIME\t12:00\ttwelve o'clock\n"
        "<eos>\t<eos>\n"
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        eval_file = os.path.join(tmp_dir, "eval.txt")
        with open(eval_file, "w") as fp:
            fp.write(eval_text)
        eval_data = load_files([eval_file])
    un_normalized, normalized, _ = training_data_to_sentences(eval_data)
    print(f"EVAL pairs: {list(zip(un_normalized, normalized))!r}")
    predictions = normalizer.normalize_list(un_normalized)
    accuracy = evaluate(
        preds=predictions, labels=normalized, input=un_normalized
    )
    print(f"EVAL accuracy: {accuracy}")
    assert accuracy == 1.0, accuracy

    # Cells 27-28: inverse text normalization; this is the inverse of the
    # cell 12 example.
    from nemo_text_processing.inverse_text_normalization.inverse_normalize import (
        InverseNormalizer,
    )

    inverse_normalizer = InverseNormalizer(lang="en")
    spoken = "we paid one hundred twenty three dollars for this desk"
    un_normalized = inverse_normalizer.inverse_normalize(spoken, verbose=False)
    print(f"ITN: {un_normalized!r}")
    assert un_normalized == "we paid $123 for this desk", un_normalized

    print("nemo_text_processing test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
