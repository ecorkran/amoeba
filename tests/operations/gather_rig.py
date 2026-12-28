"""A store, an asking checkout and a concept checkout for the ``gather`` tests."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from cf_plan_run import plan_cf_run
from committed_files.sources_repo import build_sources_repo
from git_repo import head_of
from store.seed import insert_checkout
from store_open import open_local_store
from user_configs import user_config

from amoeba.answering.settings import AnswererSettings
from amoeba.committed_files.source_files import SourcesProblem
from amoeba.config.setting_types import RulesChoice
from amoeba.operations.pause_context import PauseContext, gather
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.steps.models import PAUSE_SOURCES
from amoeba.operations.steps.models_pause import (
    PauseSourcesReply,
    PauseSourcesRequest,
)
from amoeba.operations.store_steps import LocalSteps
from amoeba.store.memberships import add_membership
from amoeba.store.models import Member, MemberSettings
from amoeba.store.programs import get_member, upsert_member, upsert_program
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import RulesFrom
from amoeba.upstream.squadron.run_file import ExecutionMode, RunFacts
from operations.program_rig import (
    ASKER_CF_ID,
    ASKING_MEMBER,
    CONCEPT_CF_ID,
    CONCEPT_MEMBER,
    CONCEPT_PATH,
    PROGRAM_ID,
    TIMEOUT,
    RoutedRun,
    build_concept_repo,
)

NOW = datetime(2026, 11, 10, 12, 0, tzinfo=UTC)
RULES_DIR = "project-documents/ai-project-guide/project-guides/rules"
#: In initiative 120's recorded plan, and the sources repo holds its design and tasks.
SLICE_PARAM = "132"
SLICE_LABEL = "132 Pipeline Supervisor"
UNUSED = TIMEOUT


def settings(*, max_chars: int = 1_000_000) -> AnswererSettings:
    return AnswererSettings(
        answer_limit=3,
        reserved_terms=(),
        rules=RulesChoice(entries=("CLAUDE.md", f"{RULES_DIR}/*.md"), optional=False),
        passages_max_chars=max_chars,
        answer_model="m",
        check_model="m",
        max_cost_usd=1.0,
    )


def facts(params: dict[str, str]) -> RunFacts:
    return RunFacts(
        params=params, execution_mode=ExecutionMode.SDK, working_directory=None
    )


@dataclass
class GatherRig:
    store: Store
    asker_repo: Path
    asker_head: str
    concept_repo: Path
    run: RoutedRun
    member: Member

    def sources(self) -> PauseSourcesReply:
        """What ``pause_sources`` reads from the store for the asker (one step)."""
        steps = LocalSteps(self.store, StepEdges(lambda: NOW, user_config))
        return steps.run(
            PAUSE_SOURCES, PauseSourcesRequest(member_id=self.member.project_id)
        )

    def join(
        self,
        program_id: str,
        *,
        concept_member: str | None = None,
        concept_path: str | None = None,
        concept_repo: Path | None = None,
    ) -> None:
        """Put the asker in a further program. A ``concept_member`` that is not yet a
        member is made one there, with a checkout at ``concept_repo`` when given."""
        with self.store.write() as transaction:
            upsert_program(
                transaction,
                program_id=program_id,
                concept_member=concept_member,
                concept_path=concept_path,
                now=NOW,
            )
            add_membership(transaction, self.member.project_id, program_id, NOW)
            if concept_member is None:
                return
            if get_member(transaction, concept_member) is None:
                _add_member(transaction, concept_member)
                if concept_repo is not None:
                    insert_checkout(
                        transaction,
                        member_id=concept_member,
                        cf_project_id=f"cf-id-of-{concept_member}",
                        path=str(concept_repo),
                        now=NOW,
                    )
            add_membership(transaction, concept_member, program_id, NOW)

    def gather(
        self, params: dict[str, str], *, max_chars: int = 1_000_000
    ) -> PauseContext | SourcesProblem:
        return gather(
            self.sources(),
            self.asker_repo,
            self.member,
            facts(params),
            settings(max_chars=max_chars),
            self.run,
            cf_project_id=ASKER_CF_ID,
        )


def _add_member(transaction: Transaction, project_id: str) -> None:
    upsert_member(
        transaction,
        settings=MemberSettings(
            project_id=project_id,
            rules_paths=("CLAUDE.md",),
            authorize_allow=(),
            authorize_deny=(),
            rules_from=RulesFrom.NAMED,
        ),
        name=project_id,
        now=NOW,
    )


@contextmanager
def gather_rig(tmp_path: Path, *, with_concept: bool = True) -> Generator[GatherRig]:
    """A program of two members: the asker (the sources repo) and the concept holder."""
    asker = build_sources_repo(tmp_path / "asker").path
    concept_repo = tmp_path / "concept-repo"
    build_concept_repo(concept_repo)
    with open_local_store(tmp_path / "amoeba.sqlite3") as store:
        with store.write() as transaction:
            upsert_program(
                transaction,
                program_id=PROGRAM_ID,
                concept_member=CONCEPT_MEMBER if with_concept else None,
                concept_path=CONCEPT_PATH if with_concept else None,
                now=NOW,
            )
            for project_id in (CONCEPT_MEMBER, ASKING_MEMBER):
                _add_member(transaction, project_id)
                add_membership(transaction, project_id, PROGRAM_ID, NOW)
            for project_id, cf_id, path in (
                (CONCEPT_MEMBER, CONCEPT_CF_ID, concept_repo),
                (ASKING_MEMBER, ASKER_CF_ID, asker),
            ):
                insert_checkout(
                    transaction,
                    member_id=project_id,
                    cf_project_id=cf_id,
                    path=str(path),
                    now=NOW,
                )
        with store.read() as transaction:
            member = get_member(transaction, ASKING_MEMBER)
        assert member is not None
        run = RoutedRun(
            concept_repo=concept_repo,
            target="main",
            fault=None,
            plan=plan_cf_run(integration_branch="", broken=False),
        )
        yield GatherRig(store, asker, head_of(asker), concept_repo, run, member)
