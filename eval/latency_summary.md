# Latency Summary

|                                        |   P50_ms |   P95_ms |
|:---------------------------------------|---------:|---------:|
| user_recording_stop -> audio_converted |   185.15 |   431.64 |
| audio_converted -> asr_complete        |   880.34 | 12792.2  |
| asr_complete -> llm_complete           |  2989.46 |  6542.82 |
| llm_complete -> tts_complete           |  1738.5  |  2091.74 |
| tts_complete -> audio_sent             |    25.34 |    30.69 |