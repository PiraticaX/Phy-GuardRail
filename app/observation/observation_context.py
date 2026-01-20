class ObservationContext:
    def __init__(self):
        self.classical_benchmarks = {}
        self.hardware_snapshots = {}
        self.cost_models = {}
        self.noise_profiles = {}

    def snapshot_id(self) -> str:
        return "obs_2026_01_locked"