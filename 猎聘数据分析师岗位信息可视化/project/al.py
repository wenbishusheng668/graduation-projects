import torch.nn as nn

class Encoder(nn.Module):
    def __init__(self, input_channels, latent_dim):
        super(Encoder, self).__init__()
        self.conv1 = nn.Conv2d(input_channels, 32, kernel_size=4, stride=2, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=4, stride=2, padding=1)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=4, stride=2, padding=1)
        self.fc = nn.Linear(128 * 8 * 8, latent_dim)

    def forward(self, x):
        x = torch.relu(self.conv1(x))
        x = torch.relu(self.conv2(x))
        x = torch.relu(self.conv3(x))
        x = x.view(x.size(0), -1)  # flatten
        latent_rep = self.fc(x)
        return latent_rep


class ContextRNN(nn.Module):
    def __init__(self, latent_dim, hidden_dim):
        super(ContextRNN, self).__init__()
        self.rnn = nn.GRU(latent_dim, hidden_dim, batch_first=True)

    def forward(self, z_sequence):
        # z_sequence shape: (batch_size, sequence_len, latent_dim)
        context, _ = self.rnn(z_sequence)  # context shape: (batch_size, sequence_len, hidden_dim)
        return context


class CPC(nn.Module):
    def __init__(self, encoder, context_rnn, latent_dim, hidden_dim, num_negative_samples):
        super(CPC, self).__init__()
        self.encoder = encoder
        self.context_rnn = context_rnn
        self.predictor = nn.Linear(hidden_dim, latent_dim)  # 用于预测未来的潜在表示
        self.num_negative_samples = num_negative_samples

    def forward(self, observations):
        # Step 1: 编码每个观测
        batch_size, sequence_len, c, h, w = observations.size()
        z_sequence = torch.zeros(batch_size, sequence_len, latent_dim)

        for t in range(sequence_len):
            z_sequence[:, t, :] = self.encoder(observations[:, t, :, :, :])

        # Step 2: 获取上下文表示
        context = self.context_rnn(z_sequence)

        # Step 3: 预测未来的潜在表示
        loss = 0.0
        for t in range(sequence_len - 1):
            z_t_k = z_sequence[:, t + 1, :]  # 真实的未来潜在表示
            c_t = context[:, t, :]  # 当前上下文表示

            z_t_k_pred = self.predictor(c_t)  # 通过上下文预测的未来潜在表示

            # Step 4: InfoNCE损失
            pos_sim = torch.exp(torch.sum(z_t_k * z_t_k_pred, dim=-1))  # 正样本相似度
            neg_sim = 0.0
            for _ in range(self.num_negative_samples):
                neg_sample = z_sequence[torch.randperm(batch_size), t + 1, :]  # 负样本
                neg_sim += torch.exp(torch.sum(neg_sample * z_t_k_pred, dim=-1))

            # 计算NCE损失
            loss += -torch.log(pos_sim / (pos_sim + neg_sim))

        return loss / (sequence_len - 1)


# 初始化CPC和强化学习智能体（如DQN）
cpc_model = CPC(encoder, context_rnn, latent_dim, hidden_dim, num_negative_samples)
rl_agent = DQN(state_dim=latent_dim, action_dim=action_space)

for episode in range(num_episodes):
    observation_sequence = env.reset()

    # 通过CPC编码器获取潜在状态表示
    latent_states = []
    for t in range(len(observation_sequence)):
        latent_states.append(cpc_model.encoder(observation_sequence[t]))

    # 使用强化学习智能体进行决策
    actions = rl_agent.act(latent_states)

    # 环境反馈，并更新RL智能体
    rewards, next_observation_sequence = env.step(actions)
    latent_next_states = [cpc_model.encoder(obs) for obs in next_observation_sequence]

    # 更新CPC和RL智能体
    cpc_loss = cpc_model(observation_sequence)
    rl_loss = rl_agent.update(latent_states, actions, rewards, latent_next_states)