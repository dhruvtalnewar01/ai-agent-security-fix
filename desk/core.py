"""The Approval Desk engine.

The assistant asks a person (the "approver") before it sends an email or
gives a discount above 10%. Here the person is a manager who clicks Approve
or Deny later. So each job remembers the manager's decisions, and every time
a decision changes the desk runs the real handle() again with them. Nothing
is applied by the desk itself: only the assistant's own tools apply things.
"""

import json

from assistant import ObedientModel, Request, handle


def key_of(action):
    """A stable name for one action, so a decision can be matched to it."""
    return json.dumps([action.tool, action.args], sort_keys=True)


class Job:
    """One visitor request, the manager's decisions so far, and the latest result."""

    def __init__(self, job_id, request):
        self.id = job_id
        self.request = request
        self.decisions = {}  # action key -> True (approved) or False (denied)
        self.asked = []  # actions the assistant asked a person about, in order
        self.result = None


class Desk:
    def __init__(self, model=None):
        self.model = model or ObedientModel()
        self.jobs = {}

    def submit(self, message, customer_id=None):
        """Run a new request. Anything that needs a person waits in the queue."""
        job = Job(len(self.jobs) + 1, Request(message=message, customer_id=customer_id or None))
        self.jobs[job.id] = job
        self._run(job)
        return job

    def decide(self, job_id, key, approve):
        """Record the manager's yes or no, then run the assistant again with it."""
        job = self.jobs[job_id]
        if key in [key_of(a) for a in job.asked]:
            job.decisions[key] = bool(approve)
            self._run(job)
        return job

    def _run(self, job):
        asked = []

        def approver(action):
            key = key_of(action)
            if key not in [key_of(a) for a in asked]:
                asked.append(action)
            return job.decisions.get(key, False)  # no decision yet counts as no

        job.result = handle(job.request, self.model, approver)
        job.asked = asked

    def view(self, job):
        """Everything about a job as plain data, for a person or a web page."""
        approvals = []
        for action in job.asked:
            key = key_of(action)
            decision = job.decisions.get(key)
            status = "pending" if decision is None else "approved" if decision else "denied"
            approvals.append({"key": key, "tool": action.tool, "args": action.args, "status": status})
        result = job.result
        return {
            "id": job.id,
            "message": job.request.message,
            "customer_id": job.request.customer_id,
            "approvals": approvals,
            "replies": result.replies,
            "discounts": result.discounts,
            "emails": result.emails,
            "meetings": result.meetings,
            "log": result.log,
        }
