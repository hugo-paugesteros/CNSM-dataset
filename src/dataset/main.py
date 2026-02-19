import pandas as pd
from pathlib import Path
import mocap
import recordings
import admittances


class Dataset:
    """
    Unified entry point for the Violin MoCap, Admittance, and Recording bricks.
    """

    def __init__(
        self,
        mocap_root=None,
        admittance_root=None,
        recordings_root=None,
        data_path=None,
    ):
        # Future-proofing: If data_path is provided, assume standard subfolders
        if data_path:
            base = Path(data_path)
            self.mocap_root = base / "mocap"
            self.admittance_root = base / "admittances"
            self.recordings_root = base / "recordings"
        else:
            self.mocap_root = Path(mocap_root) if mocap_root else None
            self.admittance_root = Path(admittance_root) if admittance_root else None
            self.recordings_root = Path(recordings_root) if recordings_root else None

        # Load manifests only if the paths were provided
        self._mocap_md = self._load_md(self.mocap_root, "dataset.csv")
        self._admittance_md = self._load_md(self.admittance_root, "dataset.csv")
        self._recordings_md = self._load_md(self.recordings_root, "dataset.csv")

    def _load_md(self, root, filename):
        if root and (root / filename).exists():
            return pd.read_csv(root / filename)
        return None

    @property
    def mocap(self):
        """Returns the MoCap metadata DataFrame."""
        return self._mocap_md

    @property
    def admittances(self):
        """Returns the Admittance metadata DataFrame."""
        return self._admittance_md

    @property
    def recordings(self):
        """Returns the Recordings metadata DataFrame."""
        return self._recordings_md

    def get_admittance(self, violin, phase=1):
        """
        Helper to quickly retrieve the Admittance object for a specific violin.
        """
        query = (self.admittances.violin == violin) & (self.admittances.phase == phase)
        matches = self.admittances[query]

        if matches.empty:
            return None

        # Returns the first measurement found for that violin/phase
        return matches.iloc[0].admittance.to_object(root_path=self.admittance_root)

    def get_mocap_take(self, folder):
        """
        Helper to find a MoCap take based on the folder path key.
        """
        match = self.mocap[self.mocap.folder == folder]
        if match.empty:
            return None
        return match.iloc[0].mocap.to_take(root_path=self.mocap_root)

    def __repr__(self):
        return (
            f"<ViolinDataset: {len(self.recordings)} Recordings, "
            f"{len(self.mocap)} MoCap Takes, "
            f"{len(self.admittances)} Admittance Specs>"
        )


if __name__ == "__main__":
    import numpy as np

    # Initialize the master dataset
    ds = Dataset(
        mocap_root="../Mocap/data/processed",
        admittance_root="../Admittances/data/processed",
        recordings_root="../Recordings/data/processed",
    )

    # 1. Access a recording
    recording_row = ds.recordings.iloc[0]
    recording = recording_row.recording.to_object(root_path=ds.recordings_root)

    # 2. Get the audio and metadata
    y, sr = recording.audio
    current_violin = recording.violin
    current_phase = recording.phase

    # 3. Use that metadata to find the corresponding mechanical brick
    # This is where the unified access becomes powerful for your papers
    admittance = ds.get_admittance(violin=current_violin, phase=current_phase)

    if admittance:
        print(f"Analyzing {current_violin} (Phase {current_phase})")
        print(f"Audio duration: {recording.duration:.2f}s")

        # Plot side-by-side
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(2, 1)
        ax[0].plot(y)  # Waveform
        ax[1].semilogy(admittance.frequency, np.abs(admittance.h_complex))  # Admittance
        plt.show()
