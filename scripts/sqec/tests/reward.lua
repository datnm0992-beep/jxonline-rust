Include("script/project/quest_reward.lua")
local quest = ProjectQuestReward(90001, "project:sqec:test-token", 25)

function before_start()
    assert(not quest.issue_item())
    assert(not quest.claim())
end

function start()
    assert(quest.start())
    assert(not quest.start())
    assert(not quest.claim())
end

function issue()
    assert(quest.issue_item())
    assert(not quest.issue_item())
end

function lose()
    assert(DelItem("project:sqec:test-token") == 1)
    assert(not quest.claim())
end

function claim()
    assert(quest.claim())
end

function retry()
    assert(not quest.claim())
    assert(not quest.start())
    assert(not quest.issue_item())
end
