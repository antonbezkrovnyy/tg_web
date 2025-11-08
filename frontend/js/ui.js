// UI rendering functions

class UI {
    /**
     * Render discussion cards
     */
    static renderDiscussions(discussions) {
        const container = document.getElementById('discussionsList');
        
        if (discussions.length === 0) {
            container.innerHTML = `
                <div class="alert alert-info text-center">
                    <i class="bi bi-info-circle"></i>
                    No discussions found. Try adjusting your filters.
                </div>
            `;
            return;
        }

        const html = discussions.map(disc => this.createDiscussionCard(disc)).join('');
        container.innerHTML = html;

        // Add click handlers
        discussions.forEach(disc => {
            const card = document.getElementById(`disc-${disc.id}`);
            if (card) {
                card.addEventListener('click', () => App.showDiscussionDetail(disc.id));
            }
        });
    }

    /**
     * Create HTML for discussion card
     */
    static createDiscussionCard(disc) {
        const priorityClass = {
            'high': 'danger',
            'medium': 'warning',
            'low': 'success'
        }[disc.priority] || 'secondary';

        const complexityStars = '⭐'.repeat(disc.complexity);
        const valuePercent = (disc.practical_value / 10) * 100;

        const keywords = disc.keywords.slice(0, 5).map(kw => 
            `<span class="badge bg-secondary keyword-badge">${kw}</span>`
        ).join(' ');

        return `
            <div class="card discussion-card" id="disc-${disc.id}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                        <h5 class="card-title mb-0">${disc.topic}</h5>
                        <span class="badge bg-${priorityClass} priority-badge">${disc.priority.toUpperCase()}</span>
                    </div>
                    
                    <div class="row g-2 mb-2">
                        <div class="col-md-6">
                            <small class="text-muted">
                                <span class="complexity-stars">${complexityStars}</span>
                                Complexity
                            </small>
                        </div>
                        <div class="col-md-6">
                            <small class="text-muted">
                                🎯 ${disc.practical_value}/10 Value
                            </small>
                            <div class="progress value-progress">
                                <div class="progress-bar bg-info" style="width: ${valuePercent}%"></div>
                            </div>
                        </div>
                    </div>

                    <div class="mb-2">
                        <small class="text-muted">
                            <i class="bi bi-people"></i> ${disc.participant_count} participants
                            <i class="bi bi-chat ms-2"></i> ${disc.message_count} messages
                        </small>
                    </div>

                    <div class="mb-2">
                        <small class="text-muted">
                            <i class="bi bi-calendar"></i> ${disc.date}
                            <i class="bi bi-chat-square-dots ms-2"></i> ${disc.chat}
                        </small>
                    </div>

                    <div class="keywords-list">
                        ${keywords}
                    </div>

                    <div class="mt-2 text-end">
                        <small class="text-primary">
                            <i class="bi bi-arrow-right-circle"></i> View Details
                        </small>
                    </div>
                </div>
            </div>
        `;
    }

    /**
     * Render pagination
     */
    static renderPagination(currentPage, totalPages) {
        const container = document.getElementById('pagination');
        
        if (totalPages <= 1) {
            container.innerHTML = '';
            return;
        }

        let html = '<ul class="pagination">';

        // Previous button
        html += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" data-page="${currentPage - 1}">Previous</a>
            </li>
        `;

        // Page numbers
        for (let i = 1; i <= totalPages; i++) {
            if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
                html += `
                    <li class="page-item ${i === currentPage ? 'active' : ''}">
                        <a class="page-link" href="#" data-page="${i}">${i}</a>
                    </li>
                `;
            } else if (i === currentPage - 3 || i === currentPage + 3) {
                html += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
        }

        // Next button
        html += `
            <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
                <a class="page-link" href="#" data-page="${currentPage + 1}">Next</a>
            </li>
        `;

        html += '</ul>';
        container.innerHTML = html;

        // Add click handlers
        container.querySelectorAll('.page-link[data-page]').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const page = parseInt(link.dataset.page);
                App.loadDiscussions(page);
            });
        });
    }

    /**
     * Render discussion detail in modal
     */
    static renderDiscussionDetail(disc) {
        document.getElementById('modalTitle').textContent = disc.topic;

        const priorityClass = {
            'high': 'danger',
            'medium': 'warning',
            'low': 'success'
        }[disc.priority] || 'secondary';

        const complexityStars = '⭐'.repeat(disc.complexity);

        const participants = disc.participants.map(p => 
            `<span class="participant-badge">${p}</span>`
        ).join(' ');

        const messageLinks = disc.message_links.map(link => 
            `<a href="${link}" target="_blank" class="btn btn-sm btn-outline-primary message-link">
                <i class="bi bi-telegram"></i> Message
            </a>`
        ).join('');

        const expertComment = disc.expert_comment;

        const html = `
            <div class="expert-section">
                <h6><i class="bi bi-graph-up"></i> Metrics</h6>
                <div class="row">
                    <div class="col-md-3">
                        <strong>Priority:</strong> 
                        <span class="badge bg-${priorityClass}">${disc.priority.toUpperCase()}</span>
                    </div>
                    <div class="col-md-3">
                        <strong>Complexity:</strong> ${complexityStars} (${disc.complexity}/5)
                    </div>
                    <div class="col-md-3">
                        <strong>Sentiment:</strong> ${disc.sentiment}
                    </div>
                    <div class="col-md-3">
                        <strong>Value:</strong> 🎯 ${disc.practical_value}/10
                    </div>
                </div>
                <div class="row mt-2">
                    <div class="col-md-6">
                        <strong>Participants:</strong> ${disc.participant_count}
                    </div>
                    <div class="col-md-6">
                        <strong>Messages:</strong> ${disc.message_count}
                    </div>
                </div>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-file-text"></i> Summary</h6>
                <p>${disc.summary}</p>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-tags"></i> Keywords</h6>
                <div>
                    ${disc.keywords.map(kw => `<span class="badge bg-secondary me-1">${kw}</span>`).join('')}
                </div>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-lightbulb"></i> Problem Analysis</h6>
                <p>${expertComment.problem_analysis}</p>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-x-circle"></i> Common Mistakes</h6>
                <ul>
                    ${expertComment.common_mistakes.map(m => `<li>${m}</li>`).join('')}
                </ul>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-check-circle"></i> Best Practices</h6>
                <ul>
                    ${expertComment.best_practices.map(p => `<li>${p}</li>`).join('')}
                </ul>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-rocket"></i> Actionable Insights</h6>
                <ul>
                    ${expertComment.actionable_insights.map(i => `<li>${i}</li>`).join('')}
                </ul>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-book"></i> Learning Resources</h6>
                <ul>
                    ${expertComment.learning_resources.map(r => 
                        `<li><a href="${r}" target="_blank">${r}</a></li>`
                    ).join('')}
                </ul>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-people"></i> Participants</h6>
                <div class="participants-list">
                    ${participants}
                </div>
            </div>

            <div class="expert-section">
                <h6><i class="bi bi-telegram"></i> Telegram Messages</h6>
                <div>
                    ${messageLinks}
                </div>
            </div>
        `;

        document.getElementById('modalBody').innerHTML = html;
    }

    /**
     * Render statistics modal
     */
    static renderStats(stats) {
        const html = `
            <div class="row g-3 mb-4">
                <div class="col-md-4">
                    <div class="card stat-card">
                        <h3 class="text-primary">${stats.total_discussions}</h3>
                        <p>Total Discussions</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card stat-card">
                        <h3 class="text-info">${stats.total_chats}</h3>
                        <p>Chats</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card stat-card">
                        <h3 class="text-success">${stats.avg_practical_value.toFixed(1)}</h3>
                        <p>Avg Value</p>
                    </div>
                </div>
            </div>

            <div class="card mb-3">
                <div class="card-header"><strong>Date Range</strong></div>
                <div class="card-body">
                    ${stats.date_range.from} → ${stats.date_range.to}
                </div>
            </div>

            <div class="card mb-3">
                <div class="card-header"><strong>By Priority</strong></div>
                <div class="card-body">
                    ${Object.entries(stats.by_priority).map(([p, count]) => {
                        const cls = { high: 'danger', medium: 'warning', low: 'success' }[p] || 'secondary';
                        return `<span class="badge bg-${cls} me-2">${p}: ${count}</span>`;
                    }).join('')}
                </div>
            </div>

            <div class="card mb-3">
                <div class="card-header"><strong>By Complexity</strong></div>
                <div class="card-body">
                    ${Object.entries(stats.by_complexity).map(([c, count]) => 
                        `<span class="badge bg-info me-2">${c}⭐: ${count}</span>`
                    ).join('')}
                </div>
            </div>

            <div class="card">
                <div class="card-header"><strong>Averages</strong></div>
                <div class="card-body">
                    <p><strong>Participants:</strong> ${stats.avg_participants.toFixed(1)}</p>
                    <p><strong>Messages:</strong> ${stats.avg_messages.toFixed(1)}</p>
                    <p class="mb-0"><strong>Practical Value:</strong> ${stats.avg_practical_value.toFixed(1)}/10</p>
                </div>
            </div>
        `;

        document.getElementById('statsBody').innerHTML = html;
    }

    /**
     * Show loading indicator
     */
    static showLoading() {
        document.getElementById('loadingIndicator').style.display = 'block';
        document.getElementById('discussionsList').style.display = 'none';
    }

    /**
     * Hide loading indicator
     */
    static hideLoading() {
        document.getElementById('loadingIndicator').style.display = 'none';
        document.getElementById('discussionsList').style.display = 'block';
    }
}
