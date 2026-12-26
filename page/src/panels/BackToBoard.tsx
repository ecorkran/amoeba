import { hrefOf, type BoardAddress } from "../address/addresses";

/** The way back to the board, in the arrangement it was last shown in. */
export function BackToBoard({ board }: { board: BoardAddress }): React.JSX.Element {
  return (
    <nav aria-label="Back">
      <a href={hrefOf(board)} className="text-accent-text">
        ‹ Board
      </a>
    </nav>
  );
}
