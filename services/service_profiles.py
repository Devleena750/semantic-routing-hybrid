from dataclasses import dataclass


@dataclass
class ServiceProfile:

    name: str
    cost: float
    latency_ms: float
    capabilities: list
    supported_intents: list
    supported_complexities: list

    def to_dict(self):

        return {

            "name": self.name,

            "cost": self.cost,

            "latency_ms": self.latency_ms,

            "capabilities": self.capabilities,

            "supported_intents":
                self.supported_intents,

            "complexity":
                self.supported_complexities

        }


class ServiceRegistry:

    def __init__(self):

        self.services = [

            ServiceProfile(
                "database",
                1,
                50,
                ["low"],
                ["general_question"],
                ["low"]
            ),

            ServiceProfile(
                "database_cache",
                0.5,
                10,
                ["low"],
                ["general_question"],
                ["low"]
            ),

            ServiceProfile(
                "calculator",
                1,
                20,
                ["low"],
                ["calculation"],
                ["low"]
            ),

            ServiceProfile(
                "calculator_fast",
                1.5,
                5,
                ["low"],
                ["calculation"],
                ["low"]
            ),

            ServiceProfile(
                "api",
                2,
                100,
                ["low", "medium"],
                [
                    "weather",
                    "currency_conversion"
                ],
                ["low", "medium"]
            ),

            ServiceProfile(
                "api_fast",
                3,
                40,
                ["low", "medium"],
                [
                    "weather",
                    "currency_conversion"
                ],
                ["low", "medium"]
            ),

            ServiceProfile(
                "search",
                3,
                300,
                [
                    "low",
                    "medium",
                    "high"
                ],
                [
                    "travel_search",
                    "hotel_search",
                    "local_search"
                ],
                [
                    "low",
                    "medium",
                    "high"
                ]
            ),

            ServiceProfile(
                "search_fast",
                5,
                120,
                [
                    "low",
                    "medium",
                    "high"
                ],
                [
                    "travel_search",
                    "hotel_search",
                    "local_search"
                ],
                [
                    "low",
                    "medium",
                    "high"
                ]
            ),

            ServiceProfile(
                "search_economy",
                2,
                500,
                [
                    "low",
                    "medium",
                    "high"
                ],
                [
                    "travel_search",
                    "hotel_search",
                    "local_search"
                ],
                [
                    "low",
                    "medium",
                    "high"
                ]
            ),

            ServiceProfile(
                "llm",
                5,
                800,
                [
                    "medium",
                    "high"
                ],
                [
                    "explanation",
                    "summarization",
                    "comparison"
                ],
                [
                    "medium",
                    "high"
                ]
            ),

            ServiceProfile(
                "llm_fast",
                8,
                300,
                [
                    "medium",
                    "high"
                ],
                [
                    "explanation",
                    "summarization",
                    "comparison"
                ],
                [
                    "medium",
                    "high"
                ]
            ),

            ServiceProfile(
                "llm_economy",
                3,
                1200,
                [
                    "medium",
                    "high"
                ],
                [
                    "explanation",
                    "summarization",
                    "comparison"
                ],
                [
                    "medium",
                    "high"
                ]
            )

        ]

    def get_all_services(self):

        return self.services

    def get_service(self, name):

        for service in self.services:

            if service.name == name:
                return service

        return None

    def get_capable_services(
            self,
            complexity,
            intent
    ):

        return [

            service

            for service in self.services

            if (
                       complexity
                       in service.supported_complexities
               )

               and (

                       intent
                       in service.supported_intents

               )

        ]