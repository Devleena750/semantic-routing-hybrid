class SemanticRouter:

    def __init__(self, classifier, optimizer):
        self.classifier = classifier
        self.optimizer = optimizer

    def route(
            self,
            query,
            cost_weight=0.7,
            latency_weight=0.3
    ):

        classification = self.classifier.classify(
            query
        )

        confidence = classification["confidence"]

        if confidence in ["very_low", "low"]:

            return {
                "status": "low_confidence",

                "classification": classification,

                "optimization": None,

                "message": (
                    "The semantic confidence is too low "
                    "to safely select a service automatically."
                )
            }

        optimization = self.optimizer.optimize(
            classification,
            cost_weight=cost_weight,
            latency_weight=latency_weight
        )

        return {
            "status": "optimized",

            "classification": classification,

            "optimization": optimization,

            "message": (
                "Query successfully classified and "
                "optimized."
            )
        }