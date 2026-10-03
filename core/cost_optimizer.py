from services.service_profiles import ServiceRegistry


class CostOptimizer:

    def __init__(
            self,
            registry=None,
            cost_weight=0.7,
            latency_weight=0.3
    ):

        self.registry = (
                registry
                or ServiceRegistry()
        )

        self.cost_weight = cost_weight
        self.latency_weight = latency_weight

    def optimize(
            self,
            classification,
            cost_weight=None,
            latency_weight=None
    ):

        cost_weight = (
            self.cost_weight
            if cost_weight is None
            else cost_weight
        )

        latency_weight = (
            self.latency_weight
            if latency_weight is None
            else latency_weight
        )

        total_weight = (
                cost_weight +
                latency_weight
        )

        if total_weight <= 0:

            raise ValueError(
                "Cost and latency weights "
                "cannot both be zero."
            )

        cost_weight /= total_weight
        latency_weight /= total_weight

        intent = classification[
            "intent"
        ]

        complexity = classification[
            "complexity"
        ]

        preferred_name = classification[
            "preferred_service"
        ]

        candidates = (
            self.registry
            .get_capable_services(
                complexity,
                intent
            )
        )

        if not candidates:

            raise ValueError(
                "No capable services found "
                "for this query."
            )

        max_cost = max(
            service.cost
            for service in candidates
        )

        max_latency = max(
            service.latency_ms
            for service in candidates
        )

        min_cost = min(
            service.cost
            for service in candidates
        )

        min_latency = min(
            service.latency_ms
            for service in candidates
        )

        candidate_results = []

        for service in candidates:

            normalized_cost = (
                service.cost / max_cost
                if max_cost > 0
                else 0
            )

            normalized_latency = (
                service.latency_ms /
                max_latency
                if max_latency > 0
                else 0
            )

            cost_component = (
                    normalized_cost *
                    cost_weight
            )

            latency_component = (
                    normalized_latency *
                    latency_weight
            )

            final_score = (
                    cost_component +
                    latency_component
            )

            candidate_results.append({

                "name": service.name,

                "cost": service.cost,

                "latency_ms":
                    service.latency_ms,

                "normalized_cost":
                    normalized_cost,

                "normalized_latency":
                    normalized_latency,

                "cost_component":
                    cost_component,

                "latency_component":
                    latency_component,

                "final_score":
                    final_score,

                "selected": False

            })

        candidate_results.sort(
            key=lambda item:
            item["final_score"]
        )

        selected = (
            candidate_results[0]
        )

        selected["selected"] = True

        selected_service = (
            self.registry.get_service(
                selected["name"]
            )
        )

        original_service = (
            self.registry.get_service(
                preferred_name
            )
        )

        if original_service is None:

            original_service = (
                selected_service
            )

        original_cost = (
            original_service.cost
        )

        optimized_cost = (
            selected_service.cost
        )

        cost_saved = (
                original_cost -
                optimized_cost
        )

        if original_cost > 0:

            optimization_percentage = (
                                              cost_saved /
                                              original_cost
                                      ) * 100

        else:

            optimization_percentage = 0

        original_latency = (
            original_service.latency_ms
        )

        optimized_latency = (
            selected_service.latency_ms
        )

        latency_saved = (
                original_latency -
                optimized_latency
        )

        best_possible_score = min(
            item["final_score"]
            for item in candidate_results
        )

        worst_possible_score = max(
            item["final_score"]
            for item in candidate_results
        )

        if worst_possible_score > 0:

            score_improvement_percentage = (

                                                   (
                                                           worst_possible_score -
                                                           selected["final_score"]
                                                   )
                                                   /
                                                   worst_possible_score

                                           ) * 100

        else:

            score_improvement_percentage = 0

        score_improvement_percentage = max(
            0,
            min(
                100,
                score_improvement_percentage
            )
        )

        reason = (
            f"{selected_service.name} was selected "
            f"because it provides the lowest combined "
            f"cost-latency score for the detected "
            f"{complexity} {intent.replace('_', ' ')} query."
        )

        service_scores = {

            item["name"]:
                item["final_score"]

            for item in candidate_results

        }

        normalized_metrics = {

            item["name"]: {

                "cost":
                    item["normalized_cost"],

                "latency":
                    item["normalized_latency"]

            }

            for item in candidate_results

        }

        score_breakdown = {

            "cost_weight":
                cost_weight,

            "latency_weight":
                latency_weight,

            "selected_final_score":
                selected["final_score"],

            "selected_cost_component":
                selected["cost_component"],

            "selected_latency_component":
                selected["latency_component"],

            "minimum_possible_score":
                best_possible_score

        }

        return {

            "original_service":
                original_service.name,

            "selected_service":
                selected_service.name,

            "original_cost":
                original_cost,

            "optimized_cost":
                optimized_cost,

            "cost_saved":
                cost_saved,

            "original_latency_ms":
                original_latency,

            "optimized_latency_ms":
                optimized_latency,

            "latency_saved_ms":
                latency_saved,

            "optimization_percentage":
                optimization_percentage,

            "score_improvement_percentage":
                score_improvement_percentage,

            "min_possible_cost":
                min_cost,

            "min_possible_latency":
                min_latency,

            "service_scores":
                service_scores,

            "normalized_metrics":
                normalized_metrics,

            "candidate_services":
                candidate_results,

            "score_breakdown":
                score_breakdown,

            "cost_weight":
                cost_weight,

            "latency_weight":
                latency_weight,

            "reason":
                reason

        }