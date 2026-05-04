import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { getCurrentUser, getUsers } from "../api/accounts";
import { getIssues } from "../api/issues";
import IssueList from "../components/IssueList";
import type { Issue } from "../types/issue";
import type { UserMini } from "../types/user";
import UserMenu from "../components/UserMenu";

export default function IssuesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [issues, setIssues] = useState<Issue[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState(() => searchParams.get("q") ?? "");
  const [status, setStatus] = useState(() => searchParams.get("status") ?? "");
  const [priority, setPriority] = useState(() => searchParams.get("priority") ?? "");
  const [assignee, setAssignee] = useState(() => searchParams.get("assignee") ?? "");
  const [reporter, setReporter] = useState(() => searchParams.get("reporter") ?? "");
  const [ordering, setOrdering] = useState(() => searchParams.get("ordering") ?? "-created_at");
  const [page, setPage] = useState(() => Number(searchParams.get("page") ?? "1"));
  const [pageSize, setPageSize] = useState(() => Number(searchParams.get("page_size") ?? "10"));
  const [quick, setQuick] = useState<"all" | "open" | "resolved" | "canceled">(
    () => (searchParams.get("quick") as "all" | "open" | "resolved" | "canceled") ?? "all"
  );
  const [currentUserId, setCurrentUserId] = useState<number | null>(null);
  const [currentUser, setCurrentUser] = useState<UserMini | null>(null);
  const [navKey, setNavKey] = useState<"all" | "mine" | "assigned">("all");
  const [users, setUsers] = useState<UserMini[]>([]);
  const [reloadKey, setReloadKey] = useState(0);
  const [pagination, setPagination] = useState({ count: 0, next: null as string | null, previous: null as string | null });
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const filtersStorageKey = "fixora:issues:show-filters";
  const [showFilters, setShowFilters] = useState(() => {
    if (typeof window === "undefined") return true;
    const stored = window.localStorage.getItem(filtersStorageKey);
    return stored ? stored === "true" : true;
  });

  useEffect(() => {
    let mounted = true;
    const loadMe = async () => {
      try {
        const me = await getCurrentUser();
        if (mounted) {
          setCurrentUserId(me.id);
          setCurrentUser({
            id: me.id,
            username: me.username,
            email: me.email,
          });
        }
      } catch {
        if (mounted) {
          setCurrentUserId(null);
          setCurrentUser(null);
        }
      }
    };
    const loadUsers = async () => {
      try {
        const data = await getUsers();
        if (mounted) setUsers(data);
      } catch {
        if (mounted) setUsers([]);
      }
    };
    void loadMe();
    void loadUsers();
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    let mounted = true;
    const load = async () => {
      setLoading(true);
      setError(null);
      const effectiveStatus =
        quick === "open"
          ? undefined
          : quick === "resolved"
          ? "RESOLVED"
          : quick === "canceled"
          ? "CANCELED"
          : status || undefined;
      try {
        const data = await getIssues({
          q: q || undefined,
          status: effectiveStatus,
          priority: priority || undefined,
          assignee: assignee ? Number(assignee) : undefined,
          reporter: reporter ? Number(reporter) : undefined,
          ordering,
          page,
          page_size: pageSize,
        });
        if (mounted) {
          setIssues(data.results);
          setPagination({ count: data.count, next: data.next, previous: data.previous });
        }
      } catch (err: any) {
        if (mounted) {
          setError(err?.response?.data?.error ?? "Failed to load issues.");
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    };
    void load();
    return () => {
      mounted = false;
    };
  }, [q, status, priority, assignee, reporter, ordering, page, pageSize, quick, reloadKey]);

  useEffect(() => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (status) params.set("status", status);
    if (priority) params.set("priority", priority);
    if (assignee) params.set("assignee", assignee);
    if (reporter) params.set("reporter", reporter);
    if (ordering) params.set("ordering", ordering);
    if (page !== 1) params.set("page", String(page));
    if (pageSize !== 10) params.set("page_size", String(pageSize));
    if (quick !== "all") params.set("quick", quick);
    setSearchParams(params);
  }, [q, status, priority, assignee, reporter, ordering, page, pageSize, quick, setSearchParams]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    window.localStorage.setItem(filtersStorageKey, String(showFilters));
  }, [filtersStorageKey, showFilters]);

  const filteredIssues = useMemo(() => {
    const scoped =
      navKey === "mine" && currentUserId
        ? issues.filter((issue) => issue.reporter?.id === currentUserId)
        : issues;
    let base: Issue[];
    if (quick === "open") {
      base = scoped.filter((issue) => issue.status === "TO_DO" || issue.status === "IN_PROGRESS");
    } else if (quick === "canceled") {
      base = scoped.filter((issue) => issue.status === "CANCELED");
    } else {
      base = navKey === "mine" ? scoped : scoped.filter((issue) => issue.status !== "CANCELED");
    }

    const query = q.trim().toLowerCase();
    if (!query) return base;
    return base.filter((issue) => {
      const tagsMatch = (issue.tags ?? []).some((tag) => tag.toLowerCase().includes(query));
      const titleMatch = issue.title?.toLowerCase().includes(query);
      const descriptionMatch = issue.description?.toLowerCase().includes(query);
      return tagsMatch || titleMatch || descriptionMatch;
    });
  }, [issues, quick, q, navKey, currentUserId]);

  const rangeStart = pagination.count === 0 ? 0 : (page - 1) * pageSize + 1;
  const rangeEnd = Math.min(pagination.count, page * pageSize);

  const toggleIssue = (issueId: number) => {
    setSelectedIds((prev) =>
      prev.includes(issueId) ? prev.filter((id) => id !== issueId) : [...prev, issueId]
    );
  };

  const toggleAllIssues = (checked: boolean) => {
    setSelectedIds(checked ? filteredIssues.map((issue) => issue.id) : []);
  };

  useEffect(() => {
    setSelectedIds((prev) => prev.filter((id) => issues.some((issue) => issue.id === id)));
  }, [issues]);

  return (
    <section className="issues-shell">
      <aside className="issues-sidebar">
        <div className="issues-brand">Fixora</div>
        <nav className="issues-nav">
          <button
            className={`issues-nav-item ${navKey === "all" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setNavKey("all");
              setAssignee("");
              setReporter("");
            }}
          >
            Issues
          </button>
          <button
            className={`issues-nav-item ${navKey === "mine" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setNavKey("mine");
              if (currentUserId) {
                setReporter(String(currentUserId));
                setAssignee("");
              }
            }}
          >
            My issues
          </button>
          <button
            className={`issues-nav-item ${navKey === "assigned" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setNavKey("assigned");
              if (currentUserId) {
                setAssignee(String(currentUserId));
                setReporter("");
              }
            }}
          >
            Assigned to me
          </button>
        </nav>
        <div className="issues-sidebar-section">
          <p className="issues-sidebar-title">Views</p>
          <button
            className={`issues-sidebar-link ${quick === "all" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setQuick("all");
              setStatus("");
            }}
          >
            All issues
          </button>
          <button
            className={`issues-sidebar-link ${quick === "open" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setQuick("open");
              setStatus("");
            }}
          >
            Open issues
          </button>
          <button
            className={`issues-sidebar-link ${quick === "resolved" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setQuick("resolved");
              setStatus("RESOLVED");
            }}
          >
            Resolved issues
          </button>
          <button
            className={`issues-sidebar-link ${quick === "canceled" ? "is-active" : ""}`}
            type="button"
            onClick={() => {
              setQuick("canceled");
              setStatus("CANCELED");
            }}
          >
            Canceled issues
          </button>
        </div>
      </aside>

      <div className="issues-main">
        <div className="issues-topbar">
          <div className="issues-search">
            <input
              className="issue-input"
              placeholder="Search issues, tags, or assignees... (e.g. status:open priority:high)"
              value={q}
              onChange={(event) => setQ(event.target.value)}
            />
          </div>
          <div className="issues-topbar-actions">
            <button
              className="auth-button"
              type="button"
              onClick={() => (window.location.href = "/issues/new")}
            >
              New issue
            </button>
            <UserMenu user={currentUser} />
          </div>
        </div>

        <header className="issues-header">
          <div>
            <h1>Issues</h1>
            <p>Track, triage, and resolve issues across your projects.</p>
          </div>
        </header>
        <div className="issues-toolbar">
          <div className="issues-quick">
            <button
              className={`issues-quick-btn ${quick === "all" ? "is-active" : ""}`}
              type="button"
              onClick={() => {
                setQuick("all");
                setStatus("");
                setPage(1);
              }}
            >
              All
            </button>
            <button
              className={`issues-quick-btn ${quick === "open" ? "is-active" : ""}`}
              type="button"
              onClick={() => {
                setQuick("open");
                setStatus("");
                setPage(1);
              }}
            >
              Open
            </button>
            <button
              className={`issues-quick-btn ${quick === "resolved" ? "is-active" : ""}`}
              type="button"
              onClick={() => {
                setQuick("resolved");
                setStatus("RESOLVED");
                setPage(1);
              }}
            >
              Resolved
            </button>
            <button
              className={`issues-quick-btn ${quick === "canceled" ? "is-active" : ""}`}
              type="button"
              onClick={() => {
                setQuick("canceled");
                setStatus("CANCELED");
                setPage(1);
              }}
            >
              Canceled
            </button>
          </div>
          <button
            className="issues-ghost issues-filters-toggle"
            type="button"
            onClick={() => setShowFilters((prev) => !prev)}
          >
            {showFilters ? "Hide filters" : "Show filters"}
          </button>
        </div>
        {showFilters && (
          <div className="issues-filters">
            <div className="issues-filter-field">
              <label htmlFor="filter-priority">Priority</label>
              <select
                id="filter-priority"
                className="issue-input"
                value={priority}
                onChange={(event) => setPriority(event.target.value)}
              >
                <option value="">All priority</option>
                <option value="HIGH">High</option>
                <option value="MEDIUM">Medium</option>
                <option value="LOW">Low</option>
              </select>
            </div>
            <div className="issues-filter-field">
              <label htmlFor="filter-assignee">Assignee</label>
              <select
                id="filter-assignee"
                className="issue-input"
                value={assignee}
                onChange={(event) => setAssignee(event.target.value)}
              >
                <option value="">Any</option>
                {users.map((user) => (
                  <option key={user.id} value={user.id}>
                    {user.username}
                  </option>
                ))}
              </select>
            </div>
            <div className="issues-filter-field">
              <label htmlFor="filter-order">Sort</label>
              <select
                id="filter-order"
                className="issue-input"
                value={ordering}
                onChange={(event) => setOrdering(event.target.value)}
              >
                <option value="-created_at">Newest</option>
                <option value="created_at">Oldest</option>
                <option value="-updated_at">Recently updated</option>
                <option value="priority">Priority (low-high)</option>
                <option value="-priority">Priority (high-low)</option>
              </select>
            </div>
            <button
              className="issues-ghost"
              type="button"
              onClick={() => {
                setQ("");
                setPriority("");
                setOrdering("-created_at");
                setPage(1);
              }}
            >
              Clear
            </button>
          </div>
        )}

        {loading && (
          <div className="issues-skeleton">
            {Array.from({ length: 4 }).map((_, index) => (
              <div key={index} className="issue-skeleton-card" />
            ))}
          </div>
        )}
        {error && (
          <div className="issues-state error">
            <span>{error}</span>
            <button className="issues-ghost" type="button" onClick={() => setReloadKey((k) => k + 1)}>
              Retry
            </button>
          </div>
        )}
        {!loading && !error && filteredIssues.length === 0 && (
          <div className="issues-empty">
            <h2>No issues yet</h2>
            <p>Create your first issue to start tracking work.</p>
            <button
              className="auth-button"
              type="button"
              onClick={() => (window.location.href = "/issues/new")}
            >
              Create issue
            </button>
          </div>
        )}
        {!loading && !error && filteredIssues.length > 0 && (
          <IssueList
            issues={filteredIssues}
            selectedIds={selectedIds}
            onToggle={toggleIssue}
            onToggleAll={toggleAllIssues}
          />
        )}
        {!loading && !error && (
          <div className="issues-pagination">
            <div>
              Showing {rangeStart}-{rangeEnd} of {pagination.count}
            </div>
            <div className="issues-pagination-controls">
              <button
                className="issues-ghost"
                type="button"
                disabled={!pagination.previous || page <= 1}
                onClick={() => setPage((prev) => Math.max(1, prev - 1))}
              >
                Previous
              </button>
              <button
                className="issues-ghost"
                type="button"
                disabled={!pagination.next}
                onClick={() => setPage((prev) => prev + 1)}
              >
                Next
              </button>
              <select
                className="issue-input"
                value={pageSize}
                onChange={(event) => {
                  setPageSize(Number(event.target.value));
                  setPage(1);
                }}
              >
                <option value={10}>10 / page</option>
                <option value={20}>20 / page</option>
                <option value={50}>50 / page</option>
              </select>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
