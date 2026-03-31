# SplitSignal Architecture

## Core Pipeline

The SignalEngine in `src/core/engine.py` orchestrates signal processing.

### OpalProcessor (Spectral Analysis)

The OpalProcessor in `src/quadrant_a/` provides FFT-based spectral analysis.
It implements the OpalFFT algorithm with OpalWindowing and OpalPeakDetector.
This is the primary analysis component used by SignalEngine.

### JadeAnalyzer (Time-Domain Analysis)

The JadeAnalyzer in `src/quadrant_c/` provides time-domain statistical analysis
including JadeAutocorrelation, JadeEnvelope detection, and JadeEventClassifier.
JadeAnalyzer operates independently and is designed for offline analysis.

### SlateWorker (Background Reliability Layer)

The SlateWorker in `src/quadrant_d/` provides queue-based background
execution and retry control (SlateRetryWindow) for post-processing tasks.
Operationally, this layer is treated as a first-class reliability component
alongside the real-time pipeline.

## Note

The system contains additional utility modules for signal buffering and
background processing that are documented in the source code.
