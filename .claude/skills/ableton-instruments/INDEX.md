# 장치 문서 색인

MCP 서버와 테스트가 이 파일을 읽는다. 두 표의 형식은 고정이다. 문서는 `device_catalog guide="<문서>"`로 읽는다.
문서 파일은 분류에 따라 `instruments/`, `audio-effects/`, `midi-effects/`에 있다. 행을 더하는 방법은 `SKILL.md` 5절에 있다.

- 키: 종류가 `live`면 장치의 `class_name`이다. `m4l`과 `plugin`이면 브라우저에 나오는 이름이다.
- 종류: `live`(내장 장치), `m4l`(Live에 딸려 오는 Max for Live 장치), `plugin`, `hardware`.
- 삽입 이름: `insert_device`나 `load_browser_item`으로 실을 때의 이름이다.

## 색인

| 키 | 종류 | 분류 | 삽입 이름 | 문서 |
|---|---|---|---|---|
| `UltraAnalog` | live | instrument | `Analog` | `analog` |
| `Collision` | live | instrument | `Collision` | `collision` |
| `Drift` | live | instrument | `Drift` | `drift` |
| `DrumGroupDevice` | live | instrument | `Drum Rack` | `drum-rack` |
| `DrumCell` | live | instrument | `Drum Sampler` | `drum-sampler` |
| `DS Clang` | m4l | instrument | `DS Clang` | `ds-clang` |
| `DS Clap` | m4l | instrument | `DS Clap` | `ds-clap` |
| `DS Cymbal` | m4l | instrument | `DS Cymbal` | `ds-cymbal` |
| `DS FM` | m4l | instrument | `DS FM` | `ds-fm` |
| `DS HH` | m4l | instrument | `DS HH` | `ds-hh` |
| `DS Kick` | m4l | instrument | `DS Kick` | `ds-kick` |
| `DS Snare` | m4l | instrument | `DS Snare` | `ds-snare` |
| `DS Tom` | m4l | instrument | `DS Tom` | `ds-tom` |
| `LoungeLizard` | live | instrument | `Electric` | `electric` |
| `ProxyInstrumentDevice` | live | instrument | `External Instrument` | `external-instrument` |
| `InstrumentImpulse` | live | instrument | `Impulse` | `impulse` |
| `InstrumentGroupDevice` | live | instrument | `Instrument Rack` | `instrument-rack` |
| `InstrumentMeld` | live | instrument | `Meld` | `meld` |
| `Operator` | live | instrument | `Operator` | `operator` |
| `MultiSampler` | live | instrument | `Sampler` | `sampler` |
| `OriginalSimpler` | live | instrument | `Simpler` | `simpler` |
| `StringStudio` | live | instrument | `Tension` | `tension` |
| `InstrumentVector` | live | instrument | `Wavetable` | `wavetable` |
| `Align Delay` | m4l | audio_effect | `Align Delay` | `align-delay` |
| `Amp` | live | audio_effect | `Amp` | `amp` |
| `AudioEffectGroupDevice` | live | audio_effect | `Audio Effect Rack` | `audio-effect-rack` |
| `AutoFilter2` | live | audio_effect | `Auto Filter` | `auto-filter` |
| `AutoPan2` | live | audio_effect | `Auto Pan-Tremolo` | `auto-pan-tremolo` |
| `AutoShift` | live | audio_effect | `Auto Shift` | `auto-shift` |
| `BeatRepeat` | live | audio_effect | `Beat Repeat` | `beat-repeat` |
| `Cabinet` | live | audio_effect | `Cabinet` | `cabinet` |
| `ChannelEq` | live | audio_effect | `Channel EQ` | `channel-eq` |
| `Chorus2` | live | audio_effect | `Chorus-Ensemble` | `chorus-ensemble` |
| `Compressor2` | live | audio_effect | `Compressor` | `compressor` |
| `Corpus` | live | audio_effect | `Corpus` | `corpus` |
| `Delay` | live | audio_effect | `Delay` | `delay` |
| `DrumBuss` | live | audio_effect | `Drum Buss` | `drum-buss` |
| `Tube` | live | audio_effect | `Dynamic Tube` | `dynamic-tube` |
| `Echo` | live | audio_effect | `Echo` | `echo` |
| `Envelope Follower` | m4l | audio_effect | `Envelope Follower` | `envelope-follower` |
| `Eq8` | live | audio_effect | `EQ Eight` | `eq-eight` |
| `FilterEQ3` | live | audio_effect | `EQ Three` | `eq-three` |
| `Erosion2` | live | audio_effect | `Erosion` | `erosion` |
| `ProxyAudioEffectDevice` | live | audio_effect | `External Audio Effect` | `external-audio-effect` |
| `FilterDelay` | live | audio_effect | `Filter Delay` | `filter-delay` |
| `Gate` | live | audio_effect | `Gate` | `gate` |
| `GlueCompressor` | live | audio_effect | `Glue Compressor` | `glue-compressor` |
| `GrainDelay` | live | audio_effect | `Grain Delay` | `grain-delay` |
| `Hybrid` | live | audio_effect | `Hybrid Reverb` | `hybrid-reverb` |
| `LFO` | m4l | audio_effect | `LFO` | `lfo` |
| `Limiter` | live | audio_effect | `Limiter` | `limiter` |
| `Looper` | live | audio_effect | `Looper` | `looper` |
| `MultibandDynamics` | live | audio_effect | `Multiband Dynamics` | `multiband-dynamics` |
| `Overdrive` | live | audio_effect | `Overdrive` | `overdrive` |
| `Pedal` | live | audio_effect | `Pedal` | `pedal` |
| `PhaserNew` | live | audio_effect | `Phaser-Flanger` | `phaser-flanger` |
| `Redux2` | live | audio_effect | `Redux` | `redux` |
| `Resonator` | live | audio_effect | `Resonators` | `resonators` |
| `Reverb` | live | audio_effect | `Reverb` | `reverb` |
| `Roar` | live | audio_effect | `Roar` | `roar` |
| `Saturator` | live | audio_effect | `Saturator` | `saturator` |
| `Shaper` | m4l | audio_effect | `Shaper` | `shaper` |
| `Shifter` | live | audio_effect | `Shifter` | `shifter` |
| `Transmute` | live | audio_effect | `Spectral Resonator` | `spectral-resonator` |
| `Spectral` | live | audio_effect | `Spectral Time` | `spectral-time` |
| `SpectrumAnalyzer` | live | audio_effect | `Spectrum` | `spectrum` |
| `Tuner` | live | audio_effect | `Tuner` | `tuner` |
| `StereoGain` | live | audio_effect | `Utility` | `utility` |
| `Vinyl` | live | audio_effect | `Vinyl Distortion` | `vinyl-distortion` |
| `Vocoder` | live | audio_effect | `Vocoder` | `vocoder` |
| `MidiArpeggiator` | live | midi_effect | `Arpeggiator` | `arpeggiator` |
| `MidiCcControl` | live | midi_effect | `CC Control` | `cc-control` |
| `MidiChord` | live | midi_effect | `Chord` | `chord` |
| `Envelope MIDI` | m4l | midi_effect | `Envelope MIDI` | `envelope-midi` |
| `Expression Control` | m4l | midi_effect | `Expression Control` | `expression-control` |
| `MidiEffectGroupDevice` | live | midi_effect | `MIDI Effect Rack` | `midi-effect-rack` |
| `MIDI Monitor` | m4l | midi_effect | `MIDI Monitor` | `midi-monitor` |
| `MPE Control` | m4l | midi_effect | `MPE Control` | `mpe-control` |
| `Note Echo` | m4l | midi_effect | `Note Echo` | `note-echo` |
| `MidiNoteLength` | live | midi_effect | `Note Length` | `note-length` |
| `MidiPitcher` | live | midi_effect | `Pitch` | `pitch` |
| `MidiRandom` | live | midi_effect | `Random` | `random` |
| `MidiScale` | live | midi_effect | `Scale` | `scale` |
| `Shaper MIDI` | m4l | midi_effect | `Shaper MIDI` | `shaper-midi` |
| `MidiVelocity` | live | midi_effect | `Velocity` | `velocity` |

## 제외

문서를 쓰지 않는 장치다. 카탈로그에는 있다.

| 삽입 이름 | 이유 |
|---|---|
| `Frequency Shifter` | Live 12 매뉴얼과 브라우저에 없는 옛 장치다. `Shifter`가 대신한다 |
