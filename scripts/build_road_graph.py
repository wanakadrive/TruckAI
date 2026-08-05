from truckai.navigation.road_graph import RoadGraphBuilder


def main():

    builder = RoadGraphBuilder()

    builder.load_dataset("dataset")

    graph = builder.build_graph()

    print()

    print(f"Edges: {len(graph)}")


if __name__ == "__main__":

    main()