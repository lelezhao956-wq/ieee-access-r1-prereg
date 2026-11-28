"""
4D-POF experiment framework package.

Refactor of 7.19-four_d_pof.py into decoupled modules. NO algorithm or
prompt content was changed -- only reorganized:

    dimensions.py            D1-D4 instruction text (verbatim from source)
    prompts.py                prompt assembly for baseline/four_d/ablated (verbatim)
    llm_client.py              LLMConfig + call_llm (verbatim)
    parsing.py                 EvalResult + response parsing (verbatim)
    data_loader.py             DataLoader   -- reads corpus, filters by direction/split
    prompt_manager.py          PromptManager -- unified condition -> (system, user)
    checkpoint_manager.py      CheckpointManager -- unified schema + resume-skip logic
    result_writer.py           ResultWriter -- writes results/raw_response/logs
    statistics_recorder.py     StatisticsRecorder -- run summary stats
    experiment_runner.py       ExperimentRunner -- unified interface, ties modules together
"""
